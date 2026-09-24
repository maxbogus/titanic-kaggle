#!/usr/bin/env python3
"""Show current login streak length.

Usage:
    uv run python scripts/streak_status.py [--state PATH] [--as-of YYYY-MM-DD]
"""

from __future__ import annotations

import argparse
import logging
import sys
from datetime import date, datetime
from pathlib import Path

from kaggle_boost.streak import current_streak, load_state

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("streak_status")

REPO_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_STATE = REPO_ROOT / "ml" / "streak" / "state.json"


# Kaggle login-streak badge thresholds
THRESHOLDS: list[tuple[int, str]] = [
    (365, "year-long-login-streak"),
    (100, "100-day-login-streak"),
    (30, "30-day-login-streak"),
    (7, "7-day-login-streak"),
]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--state", type=Path, default=DEFAULT_STATE)
    parser.add_argument("--as-of", type=str, default=None, help="ISO date (default: today)")
    args = parser.parse_args(argv)

    if args.as_of:
        try:
            today = date.fromisoformat(args.as_of)
        except ValueError:
            logger.error("Invalid --as-of: %s", args.as_of)
            return 2
    else:
        today = datetime.now().date()

    state = load_state(args.state)
    streak = current_streak(state, today=today)

    print(f"Login streak as of {today.isoformat()}: {streak} day(s)")
    print(f"Total days tracked: {len(state.dates)}")
    if streak:
        first = state.dates[0]
        last = state.dates[-1]
        print(f"Range: {first} -> {last}")

    print("\nBadge thresholds:")
    for threshold, slug in THRESHOLDS:
        marker = "X" if streak >= threshold else " "
        print(f"  [{marker}] {threshold:>3} days -> {slug}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
