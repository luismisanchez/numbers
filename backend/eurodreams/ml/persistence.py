"""Model persistence for EuroDreams ML.

Provides:
- save_model(): Save a trained model to disk
- load_model(): Load a previously saved model
"""

import os
import pickle
from typing import Any, Optional


def save_model(model: Any, path: str) -> str:
    """Save a trained model to disk using pickle.

    Args:
        model: Trained sklearn model.
        path: File path to save to.

    Returns:
        Absolute path where the model was saved.
    """
    path = os.path.abspath(path)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        pickle.dump(model, f)
    return path


def load_model(path: str) -> Any:
    """Load a previously saved model from disk.

    Args:
        path: File path to the saved model.

    Returns:
        Deserialized model object.

    Raises:
        FileNotFoundError: If the model file doesn't exist.
    """
    path = os.path.abspath(path)
    if not os.path.exists(path):
        raise FileNotFoundError(f"Model not found at: {path}")
    with open(path, "rb") as f:
        model = pickle.load(f)
    return model


def load_model_version_info(path: str) -> Optional[dict[str, Any]]:
    """Load a saved model and extract version info.

    Extracts n_draws_ attribute to detect if new data is available.

    Args:
        path: File path to the saved model.

    Returns:
        Dict with 'n_draws' key, or None if model doesn't exist.
    """
    path = os.path.abspath(path)
    if not os.path.exists(path):
        return None
    try:
        with open(path, "rb") as f:
            obj = pickle.load(f)
        # obj can be a model directly, or a tuple (model, report)
        if isinstance(obj, tuple):
            model = obj[0]
        else:
            model = obj
        n_draws = getattr(model, "n_draws_", None)
        return {"n_draws": n_draws}
    except Exception:
        return None
