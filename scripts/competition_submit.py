#!/usr/bin/env python3
"""Submit predictions/submission.csv to a Kaggle competition.

Usage:
    uv run python scripts/competition_submit.py --competition titanic --dry-run
    uv run python scripts/competition_submit.py --competition titanic
    uv run python scripts/competition_submit.py --competition titanic --status

Wraps `kaggle competitions submit`, validates the CSV against the registered
competition contract BEFORE submitting (saves submission slots), and appends
the result to docs/ledger/submissions.jsonl.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import logging
import subprocess
import sys
from pathlib import Path

import pandas as pd

_REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(_REPO_ROOT / "src"))

from kaggle_boost.submit import (  # noqa: E402
    load_credentials,
    record_submission,
    resolve_slug,
    submit_via_cli,
    validate_submission,
)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    stream=sys.stderr,
)
logger = logging.getLogger("competition_submit")

DEFAULT_SUBMISSION = _REPO_ROOT / "predictions" / "submission.csv"
DEFAULT_LEDGER = _REPO_ROOT / "docs" / "ledger" / "submissions.jsonl"


def _git_sha() -> str:
    try:
        sha = subprocess.run(
            ["git", "rev-parse", "--short", "HEAD"],
            capture_output=True,
            text=True,
            cwd=_REPO_ROOT,
            check=True,
        ).stdout.strip()
        return sha
    except Exception:
        return "local"


def cmd_submit(args: argparse.Namespace) -> int:
    csv_path: Path = args.submission
    if not csv_path.exists():
        logger.error("Submission file not found: %s", csv_path)
        return 2

    slug = resolve_slug(args.competition)
    df = pd.read_csv(csv_path)
    try:
        validate_submission(df, competition=slug)
    except (ValueError, NotImplementedError) as e:
        logger.error("Validation failed: %s", e)
        return 3
    logger.info("Validated submission: %d rows, columns=%s", len(df), list(df.columns))

    if args.dry_run:
        logger.info("--dry-run: skipping actual submission.")
        return 0

    credentials = load_credentials()
    ts = dt.datetime.now(dt.UTC).isoformat()
    message = f"{args.note} | git={_git_sha()} | ts={ts}"
    if len(message) > 100:
        message = message[:97] + "..."

    result = submit_via_cli(
        competition=slug,
        csv_path=csv_path,
        message=message,
        credentials=credentials,
        timeout=120,
    )
    logger.info(
        "kaggle exit=%d\nstdout=%s\nstderr=%s",
        result.returncode,
        result.stdout[:500],
        result.stderr[:500],
    )

    if result.returncode != 0:
        logger.error("Submission failed (exit %d). See output above.", result.returncode)
        return 1

    record_submission(
        ledger_path=args.ledger,
        ts=ts,
        competition=slug,
        note=args.note,
        score=args.score,
        extra={
            "submission_file": str(csv_path),
            "git_sha": _git_sha(),
            "kaggle_exit": result.returncode,
            "kaggle_message": message,
            "stdout_excerpt": result.stdout[:200].strip(),
        },
    )
    logger.info("Submission recorded in %s", args.ledger)
    return 0


def cmd_status(args: argparse.Namespace) -> int:
    slug = resolve_slug(args.competition)
    result = subprocess.run(
        ["kaggle", "competitions", "submissions", slug, "--format", "json", "--page-size", "5"],
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode != 0:
        logger.error("Failed to fetch status: %s", result.stderr)
        return 1
    try:
        rows = json.loads(result.stdout)
    except json.JSONDecodeError:
        logger.error("Could not parse Kaggle response: %s", result.stdout[:300])
        return 1
    if not rows:
        print("No submissions yet for", slug)
        return 0
    print(f"Last {len(rows)} submissions for {slug}:")
    for r in rows:
        score = r.get("publicScore", "?")
        ref = r.get("ref", "?")
        ref_str = str(ref)[:30] if not isinstance(ref, str) else ref[:30]
        print(f"  - {r.get('date','?')}  score={score}  ref={ref_str}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--competition", required=True, help="Competition alias or slug")
    parser.add_argument(
        "--submission", type=Path, default=DEFAULT_SUBMISSION,
        help=f"Path to submission CSV (default: {DEFAULT_SUBMISSION})",
    )
    parser.add_argument(
        "--ledger", type=Path, default=DEFAULT_LEDGER,
        help=f"Path to submissions.jsonl (default: {DEFAULT_LEDGER})",
    )
    parser.add_argument("--note", default="manual-submit", help="Note for the submission message")
    parser.add_argument("--score", type=float, default=None, help="Optional score to record in ledger")
    parser.add_argument("--dry-run", action="store_true", help="Validate only, do not submit")
    parser.add_argument("--status", action="store_true", help="Show last submissions (alias)")

    args = parser.parse_args(argv)

    if args.status:
        return cmd_status(args)
    return cmd_submit(args)


if __name__ == "__main__":
    sys.exit(main())
