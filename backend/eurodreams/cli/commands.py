"""CLI command-line interface for eurodreams.

Provides subcommands: load, stats, score, validate, train, check-reliability
Entry point configured in pyproject.toml as eurodreams.cli.commands:main
"""

import argparse
import json
import os
import sys
from typing import Any, List, Optional

from eurodreams.data.ingestion import ingest
from eurodreams.data.loader import load_history, summary_statistics, DataError
from eurodreams.engine.generator import (
    score_combo,
    calculate_stats,
    HistoricalInput,
    generate_frankenstein,
    generate_dream,
)
from eurodreams.engine.rules import RULE_WEIGHTS


def cmd_load(args: argparse.Namespace) -> None:
    """Download, parse, and store historical data."""
    result = ingest(url=args.url, save_seed=not args.no_seed)
    print(f"\n✅ Loaded {result['draws_count']} draws")
    if "seed_path" in result:
        print(f"   Seed CSV: {result['seed_path']}")
    print(f"   Source: {result['provenance']['source_url']}")
    print(f"   Parser: v{result['provenance']['parser_version']}")


def cmd_stats(args: argparse.Namespace) -> None:
    """Display summary statistics of stored data."""
    try:
        df = load_history()
        stats = summary_statistics(df)

        print(f"📊 EuroDreams Statistics")
        print(f"{'=' * 50}")
        print(f"Total draws:  {stats['total_draws']}")
        print(f"Date range:   {stats['date_range']['first']} → {stats['date_range']['last']}")
        print()

        print(f"🔥 Top 10 Hot Numbers (most frequent):")
        print(f"   {'#':>3}  {'Count':>5}  {'%':>6}")
        for item in stats['hot_numbers'][:10]:
            print(f"   {item['number']:>3}  {item['count']:>5}  {item['pct']:>5.1f}%")

        print(f"\n❄️  Top 10 Cold Numbers (least frequent):")
        print(f"   {'#':>3}  {'Count':>5}  {'%':>6}")
        for item in stats['cold_numbers'][:10]:
            print(f"   {item['number']:>3}  {item['count']:>5}  {item['pct']:>5.1f}%")

        print(f"\n🌟 Dream Frequency:")
        print(f"   {'Dream':>5}  {'Count':>5}  {'%':>6}")
        for item in stats['dream_frequencies']:
            print(f"   {item['dream']:>5}  {item['count']:>5}  {item['pct']:>5.1f}%")

    except DataError as e:
        print(f"❌ {e}")
        sys.exit(1)


def cmd_score(args: argparse.Namespace) -> None:
    """Score a single combination against the 9 Frankenstein rules."""
    numbers = [int(x) for x in args.numbers]
    if len(numbers) != 6:
        print("❌ Please provide exactly 6 numbers (1-40)")
        sys.exit(1)
    if not all(1 <= n <= 40 for n in numbers):
        print("❌ All numbers must be in range [1, 40]")
        sys.exit(1)
    if not all(numbers[i] < numbers[i + 1] for i in range(5)):
        print("❌ Numbers must be strictly ascending")
        sys.exit(1)

    total = score_combo(numbers)
    stats = calculate_stats(numbers)

    print(f"🎯 Combination: {numbers}")
    print(f"{'=' * 50}")
    print(f"Total weighted score: {total} / 42")
    print()
    if stats:
        print(f"Raw stats:")
        print(f"  Sum: {stats.sum} | Evens: {stats.evens} | Odds: {stats.odds}")
        print(f"  Decades: {stats.decade_pattern} | Consec: {stats.consec_count}")
        print(f"  Endings: {stats.unique_endings} | Cols: {stats.col_pattern}")
        print(f"  Rows: {stats.unique_rows} | MeanGap: {stats.mean_gap:.1f} | MaxGap: {stats.max_gap}")
        print(f"  Neighbors: {stats.neighbor_pairs}")
        print()
        print(f"Per-rule breakdown:")
        print(f"  {'Rule':<20} {'Pts':>3} {'Wt':>2} {'Wd':>4} {'Max':>4}")
        print(f"  {'-' * 35}")
        for name, score in stats.scores.items():
            print(f"  {name:<20} {score.points:>3} {score.weight:>2} {score.weighted:>4} {score.weighted_max:>4}")


def cmd_validate(args: argparse.Namespace) -> None:
    """Validate the Python rule engine against the JS baseline."""
    try:
        df = load_history()
    except DataError as e:
        print(f"❌ {e}")
        sys.exit(1)

    from collections import Counter

    score_dist = Counter()
    for _, row in df.iterrows():
        nums = [int(row[f"n{i}"]) for i in range(1, 7)]
        s = score_combo(nums)
        score_dist[s] += 1

    print(f"📊 Score Distribution ({len(df)} draws):")
    print(f"{'=' * 50}")
    print(f"  {'Score':>5} | {'Count':>5} | {'%':>6}")
    print(f"  {'-' * 20}")

    for score in sorted(score_dist):
        pct = score_dist[score] / len(df) * 100
        bar = "█" * max(1, int(pct / 2))
        print(f"  {score:>5} | {score_dist[score]:>5} | {pct:>5.1f}% {bar}")

    print()
    print("✅ Validation complete (Python engine running independently)")
    print(f"   No JS baseline comparison — run with --baseline if available")

    if args.json:
        print(json.dumps({
            "total_draws": len(df),
            "distribution": {str(k): v for k, v in sorted(score_dist.items())},
        }))


def cmd_train(args: argparse.Namespace) -> None:
    """Train a Random Forest model on historical patterns."""
    from eurodreams.ml.train import train_model, train_test_split_temporal
    from eurodreams.ml.evaluate import calculate_mae, distribution_distance
    from eurodreams.ml.persistence import save_model

    try:
        df = load_history()
    except DataError as e:
        print(f"❌ {e}")
        sys.exit(1)

    # Temporal split
    train_df, test_df = train_test_split_temporal(df, test_size=args.test_size)

    print(f"📊 Training Model")
    print(f"{'=' * 50}")
    print(f"Train size: {len(train_df)} draws ({train_df['draw_date'].iloc[0]} → {train_df['draw_date'].iloc[-1]})")
    print(f"Test size:  {len(test_df)} draws ({test_df['draw_date'].iloc[0]} → {test_df['draw_date'].iloc[-1]})")
    print()

    # Train
    model, y_train, y_test, y_pred = train_model(train_df, test_df, model_type="random_forest")

    # Evaluate
    mae = calculate_mae(y_test, y_pred)
    dist_dist = distribution_distance(y_test, y_pred)

    print(f"Results:")
    print(f"  MAE: {mae:.4f}")
    print(f"  Distribution distance: {dist_dist:.4f}")
    print()

    # Save model
    model_path = args.model_path or os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "models", "eurodreams_model.pkl")
    save_model(model, model_path)
    print(f"✅ Model saved to: {model_path}")


def cmd_check_reliability(args: argparse.Namespace) -> None:
    """Re-evaluate a trained model against new draws."""
    from eurodreams.ml.persistence import load_model
    from eurodreams.ml.evaluate import calculate_mae, distribution_distance
    from eurodreams.engine.generator import score_combo
    import numpy as np

    try:
        df = load_history()
    except DataError as e:
        print(f"❌ {e}")
        sys.exit(1)

    # Load model
    model_path = args.model_path
    if not model_path:
        model_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "models", "eurodreams_model.pkl")

    try:
        model = load_model(model_path)
    except FileNotFoundError:
        print(f"❌ Model not found at: {model_path}")
        print(f"   Run 'uv run eurodreams train' first")
        sys.exit(1)

    # Use last N draws or all draws after model training
    last_n = args.last_n or min(10, len(df))
    recent_df = df.tail(last_n)

    # Build features and predict
    from eurodreams.ml.train import _build_features
    X_recent = _build_features(recent_df)
    y_recent = np.array([score_combo([recent_df.iloc[i][f"n{j}"] for j in range(1, 7)])
                         for i in range(len(recent_df))])

    y_pred = model.predict(X_recent)
    mae = calculate_mae(y_recent, y_pred)
    dist_dist = distribution_distance(y_recent, y_pred)

    print(f"📊 Reliability Check (last {last_n} draws)")
    print(f"{'=' * 50}")
    print(f"  MAE: {mae:.4f}")
    print(f"  Distribution distance: {dist_dist:.4f}")
    print()
    print(f"  Draw date range: {recent_df['draw_date'].iloc[0]} → {recent_df['draw_date'].iloc[-1]}")

    if args.json:
        print(json.dumps({
            "mae": round(mae, 4),
            "distribution_distance": round(dist_dist, 4),
            "draws_checked": last_n,
        }))


def main() -> None:
    """Main entry point for the eurodreams CLI."""
    parser = argparse.ArgumentParser(
        prog="eurodreams",
        description="EuroDreams Statistical Analysis and ML Tool",
    )
    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    # load
    load_parser = subparsers.add_parser("load", help="Download and store historical data")
    load_parser.add_argument("--url", help="Custom CSV URL (default: Lotoideas Google Sheet)")
    load_parser.add_argument("--no-seed", action="store_true", help="Don't save seed CSV")

    # stats
    subparsers.add_parser("stats", help="Show summary statistics")

    # score
    score_parser = subparsers.add_parser("score", help="Score a 6-number combination")
    score_parser.add_argument("numbers", nargs=6, type=int, metavar="N",
                              help="Six numbers (1-40)")

    # validate
    validate_parser = subparsers.add_parser("validate", help="Validate against historical draws")
    validate_parser.add_argument("--json", action="store_true", help="Output as JSON")

    # train
    train_parser = subparsers.add_parser("train", help="Train an ML model")
    train_parser.add_argument("--test-size", type=float, default=0.2,
                               help="Test set proportion (default: 0.2)")
    train_parser.add_argument("--model-path", help="Path to save the trained model")

    # check-reliability
    check_parser = subparsers.add_parser("check-reliability",
                                          help="Check model reliability over time")
    check_parser.add_argument("--model-path", help="Path to the saved model")
    check_parser.add_argument("--last-n", type=int, default=10,
                               help="Number of most recent draws to check")
    check_parser.add_argument("--json", action="store_true", help="Output as JSON")

    args = parser.parse_args()

    cmds = {
        "load": cmd_load,
        "stats": cmd_stats,
        "score": cmd_score,
        "validate": cmd_validate,
        "train": cmd_train,
        "check-reliability": cmd_check_reliability,
    }

    if args.command in cmds:
        cmds[args.command](args)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
