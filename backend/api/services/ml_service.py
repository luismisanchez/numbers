"""MLService: singleton service for model lifecycle management.

Handles:
- Lazy loading of the trained model (first /predict)
- Async training in a background thread (threading.Lock for safety)
- Progress polling via training_state dict
- Auto-detection of new draws in DB (FR-010)
"""

from __future__ import annotations

import os
import threading
import time
from typing import Any, Optional

import numpy as np

from eurodreams.data.loader import load_history, DataError
from eurodreams.ml.predict import (
    MODEL_PATH, predict_combination, predict_dream, _get_provenance_info,
)
from eurodreams.ml.evaluate import WalkForwardReport
from eurodreams.data.loader import summary_statistics


class MLService:
    """Singleton service managing model lifecycle and predictions."""

    def __init__(self):
        self._model: Any = None
        self._report: Optional[WalkForwardReport] = None
        self._n_draws: int = 0  # track DB draw count for retrain detection
        self._lock = threading.Lock()
        self.training_state: dict = {
            "status": "idle",
            "progress": 0,
            "total": 0,
            "result": None,
            "detail": None,
        }

    def _train_in_background(self) -> None:
        """Run model training + walk-forward in a background thread."""
        with self._lock:
            self.training_state["status"] = "training"
            self.training_state["progress"] = 0
            self.training_state["total"] = 1

        # Start a timer thread that estimates progress when stalled
        # (walk-forward runs without callbacks for ~80s)
        self._start_progress_timer()

        def on_progress(cur: int, total: int) -> None:
            with self._lock:
                self.training_state["progress"] = cur
                self.training_state["total"] = total

        try:
            model, report = predict_combination(
                method="temporal", top_n=1, on_progress=on_progress
            )
            # Capture n_draws for retrain detection
            df = load_history()
            with self._lock:
                self._model = model
                self._report = report
                self._n_draws = len(df)
                self.training_state["status"] = "complete"
                self.training_state["progress"] = self.training_state["total"]
        except Exception as e:
            with self._lock:
                self.training_state["status"] = "error"
                self.training_state["detail"] = str(e)

    def _start_progress_timer(self, estimated_seconds: int = 90) -> None:
        """Background thread that estimates walk-forward progress when stalled.

        The walk-forward phase (~80s) doesn't call on_progress, so the
        progress bar would stall at 99%. This timer detects stalls and
        advances progress based on elapsed time.
        """
        def _tick():
            stall_start: Optional[float] = None
            last = (0, 1)
            while True:
                with self._lock:
                    if self.training_state["status"] != "training":
                        return
                    cur, total = self.training_state["progress"], self.training_state["total"]

                now = (cur, total)
                if now == last:
                    if stall_start is None:
                        stall_start = time.time()
                    else:
                        elapsed = time.time() - stall_start
                        if elapsed > 3 and total > 1:  # stalled >3s with real total
                            estimate = int((elapsed / estimated_seconds) * total)
                            if cur < estimate < total:
                                with self._lock:
                                    self.training_state["progress"] = estimate
                else:
                    stall_start = None
                    last = now

                time.sleep(2)

        thread = threading.Thread(target=_tick, daemon=True)
        thread.start()

    def get_or_train_model(self) -> bool:
        """Ensure model is loaded; start async training if needed.

        Returns:
            True if model is ready, False if training just started or
            already in progress (caller should poll /training/status).
        """
        with self._lock:
            # Already training — don't start a second thread
            if self.training_state["status"] == "training":
                return False

            if self._model is not None:
                # Check if retrain needed
                try:
                    df = load_history()
                    if len(df) != self._n_draws:
                        # New data — retrain
                        self._model = None
                        self._report = None
                        self._n_draws = 0
                    else:
                        return True
                except DataError:
                    return False

        # No model or stale — start async training
        thread = threading.Thread(target=self._train_in_background, daemon=True)
        thread.start()
        return False

    def get_training_status(self) -> dict:
        """Return current training state (thread-safe)."""
        with self._lock:
            return dict(self.training_state)

    def predict(
        self, method: str = "temporal", top_n: int = 1
    ) -> Optional[tuple[Any, Any]]:
        """Run prediction using cached model.

        Returns:
            Tuple of (results, WalkForwardReport) or None if model not ready.
        """
        with self._lock:
            if self._model is None:
                return None
            # predict_combination returns (results, report)
            results, report = predict_combination(
                method=method, top_n=top_n
            )
            # Use cached report if temporal, keep engine report as-is
            if method == "temporal" and self._report:
                report = self._report
            return results, report

    def get_feature_importance(self, top: int = 15) -> Optional[list[dict]]:
        """Extract feature importances from the cached model.

        Loads the saved .pkl from disk since self._model stores prediction
        results, not the sklearn model itself. Aggregates feature_importances_
        across all 40 estimators in the MultiOutputClassifier.

        Args:
            top: Number of top features to return (0 = all).

        Returns:
            List of dicts with name, importance, category, sorted descending,
            or None if model is not cached or can't be loaded.
        """
        try:
            from eurodreams.ml.persistence import load_model
            from eurodreams.ml.predict import MODEL_PATH

            if not os.path.exists(MODEL_PATH):
                return None

            obj = load_model(MODEL_PATH)
            # Saved as (model, report) tuple
            if isinstance(obj, tuple):
                model = obj[0]
            else:
                model = obj
        except Exception:
            return None

        try:
            estimators = getattr(model, "estimators_", [])
        except Exception:
            return None

        if not estimators:
            return None

        n_est = len(estimators)
        n_feat = len(estimators[0].feature_importances_)

        # Average importances across all estimators
        avg = np.zeros(n_feat, dtype=np.float64)
        for est in estimators:
            avg += est.feature_importances_
        avg /= n_est

        # Build feature names matching _build_temporal_training_data order
        names = self._make_feature_names(n_feat)

        # Categorize
        items = []
        for i in range(n_feat):
            name = names[i] if i < len(names) else f"feature_{i}"
            cat = self._categorize_feature(name)
            items.append({"name": name, "importance": float(avg[i]), "category": cat})

        items.sort(key=lambda x: -x["importance"])
        if top > 0:
            items = items[:top]
        return items

    @staticmethod
    def _make_feature_names(n: int) -> list[str]:
        """Generate feature names matching _build_temporal_training_data order.

        40 gaps + 40 freq10 + 40 freq30 + 40 freq_all + autocorr + draw_idx
        + optionally 10 frankenstein scores.
        """
        names = []
        # gaps 1-40
        names.extend(f"gap_{i:02d}" for i in range(1, 41))
        # freq_recent_10 1-40
        names.extend(f"freq10_{i:02d}" for i in range(1, 41))
        # freq_recent_30 1-40
        names.extend(f"freq30_{i:02d}" for i in range(1, 41))
        # freq_all 1-40
        names.extend(f"freq_all_{i:02d}" for i in range(1, 41))
        # meta
        names.append("autocorr")
        names.append("draw_idx")
        # frankenstein scores if present
        if n > len(names):
            fk_keys = ["sum", "parity", "decades", "endings", "rows",
                       "columns", "consecutiveness", "gaps", "neighbors"]
            for k in fk_keys:
                names.append(f"score_{k}")
            names.append("score_total")
        # Pad if somehow more features than expected
        while len(names) < n:
            names.append(f"extra_{len(names)}")
        return names[:n]

    @staticmethod
    def _categorize_feature(name: str) -> str:
        if name.startswith("gap_"):
            return "gaps"
        if name.startswith("freq"):
            return "frecuencias"
        if name.startswith("score_"):
            return "frankenstein"
        return "meta"

    def get_provenance(self) -> dict:
        """Return data provenance from DB."""
        return _get_provenance_info()

    def get_stats(self) -> dict:
        """Return summary statistics from DB."""
        df = load_history()
        return summary_statistics(df)

    def get_draws_count(self) -> int:
        """Return total draws in DB."""
        try:
            df = load_history()
            return len(df)
        except DataError:
            return 0

    def get_feature_count(self) -> int:
        """Return number of features in the cached model, or 0 if not cached."""
        try:
            from eurodreams.ml.persistence import load_model
            from eurodreams.ml.predict import MODEL_PATH

            if not os.path.exists(MODEL_PATH):
                return 0
            obj = load_model(MODEL_PATH)
            if isinstance(obj, tuple):
                model = obj[0]
            else:
                model = obj
            estimators = getattr(model, "estimators_", [])
            if not estimators:
                return 0
            return len(estimators[0].feature_importances_)
        except Exception:
            return 0

    def force_retrain(self) -> bool:
        """Force model retrain: invalidate cache and start async training.

        Deletes the cached .pkl file on disk so predict_combination
        cannot reload it and must actually train from scratch.

        Returns:
            True if training was started, False if already training.
        """
        with self._lock:
            if self.training_state["status"] == "training":
                return False  # already training
            self._model = None
            self._report = None
            self._n_draws = 0
            self.training_state["status"] = "idle"
            self.training_state["progress"] = 0
            self.training_state["total"] = 0
            self.training_state["detail"] = None

        # Delete the .pkl on disk so _needs_retrain() returns True
        try:
            if os.path.exists(MODEL_PATH):
                os.remove(MODEL_PATH)
        except OSError:
            pass  # best effort — training will still run if file gone

        thread = threading.Thread(target=self._train_in_background, daemon=True)
        thread.start()
        return True


# Singleton instance — shared across all routers
ml_service = MLService()
