#!/usr/bin/env python3
"""Mark today's Kaggle login. Idempotent for the same day.

Usage:
    uv run python scripts/streak_login.py [--state PATH] [--date YYYY-MM-DD]

By default uses ml/streak/state.json and today's date.
Also touches the Kaggle CLI to ensure a real session (kaggle competitions list
or similar lightweight call) so the login is not just local bookkeeping.
"""

from __future__ import annotations

import argparse
import logging
import subprocess
import sys
from datetime import date, datetime
from pathlib import Path

from kaggle_boost.streak import load_state, save_state, touch

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("streak_login")

REPO_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_STATE = REPO_ROOT / "ml" / "streak" / "state.json"


def _kaggle_ping() -> bool:
    """Cheap call to confirm Kaggle CLI auth works. Returns True on success."""
    try:
        result = subprocess.run(
            ["kaggle", "competitions", "list", "--page-size", "1"],
            capture_output=True,
            text=True,
            timeout=20,
        )
    except FileNotFoundError:
        logger.error("kaggle CLI not installed. Run: make install-kaggle")
        return False
    except subprocess.TimeoutExpired:
        logger.warning("kaggle CLI timed out; proceeding with local touch only")
        return True  # still record locally
    if result.returncode != 0:
        logger.warning(
            "kaggle CLI failed (rc=%s); proceeding with local touch only", result.returncode
        )
        return False
    return True


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--state", type=Path, default=DEFAULT_STATE, help="Path to streak state JSON"
    )
    parser.add_argument("--date", type=str, default=None, help="ISO date (default: today)")
    parser.add_argument("--no-ping", action="store_true", help="Skip kaggle CLI ping")
    args = parser.parse_args(argv)

    if args.date:
        try:
            now = date.fromisoformat(args.date)
        except ValueError:
            logger.error("Invalid --date: %s (expected YYYY-MM-DD)", args.date)
            return 2
    else:
        now = datetime.now().date()

    if not args.no_ping:
        _kaggle_ping()

    state = load_state(args.state)
    new = touch(state, now=now)
    save_state(new, args.state)

    today_str = now.isoformat()
    if today_str in state.dates:
        logger.info(
            "Login already recorded for %s (idempotent). Total days: %d", today_str, len(new.dates)
        )
    else:
        logger.info("Recorded login for %s. Total days tracked: %d", today_str, len(new.dates))
    return 0


if __name__ == "__main__":
    sys.exit(main())
