"""Kaggle competition submission helpers.

Public API:
    Credentials               - dataclass: {token, token_path}
    load_credentials(path)    - read token from disk, enforce chmod 600
    resolve_slug(alias)       - normalize a friendly alias (e.g. "titanic") to a Kaggle slug
    validate_submission(df)   - raise ValueError if CSV doesn't match competition contract
    record_submission(...)    - append one JSONL line to docs/ledger/submissions.jsonl
    submit_via_cli(...)       - shell out to `kaggle competitions submit` (subprocess)

The actual `kaggle competitions submit` call lives in the CLI script
(`scripts/competition_submit.py`) and is NOT part of the unit tests —
running it requires a real Kaggle token and consumes one submission slot.
"""

from __future__ import annotations

import json
import logging
import subprocess
from dataclasses import dataclass
from pathlib import Path

import pandas as pd

logger = logging.getLogger(__name__)


# === Slug resolution ======================================================


# Friendly alias → Kaggle canonical slug. Add entries as we onboard more
# competitions. Unknown aliases fall through unchanged.
_SLUG_ALIASES: dict[str, str] = {
    "titanic": "titanic",
    "titanic-gs": "titanic",
}


def resolve_slug(alias: str) -> str:
    """Map a friendly alias to a Kaggle competition slug.

    - Lower-cases input (Kaggle slugs are canonically lowercase).
    - Looks up in `_SLUG_ALIASES` first.
    - Unknown aliases pass through unchanged so the user gets a useful
      error from `kaggle competitions submit` rather than a silent mapping.
    """
    canonical = alias.strip().lower()
    return _SLUG_ALIASES.get(canonical, canonical)


# === Competition contracts ================================================


# Each competition has its own submission contract. Validation is a contract
# check: if the CSV doesn't match, the Kaggle API will reject it anyway,
# but doing this client-side gives a clearer error and saves a submission slot.
@dataclass(frozen=True, slots=True)
class SubmissionContract:
    """Schema requirements for a Kaggle competition submission."""

    id_column: str
    target_column: str
    n_rows: int
    binary_target: bool = False  # True for {0,1}, False for probabilities


_CONTRACTS: dict[str, SubmissionContract] = {
    # Titanic is the canonical "binary {0,1}" case
    "titanic": SubmissionContract(
        id_column="PassengerId",
        target_column="Survived",
        n_rows=418,
        binary_target=True,
    ),
}


def _contract_for(competition: str) -> SubmissionContract:
    """Return the contract for `competition`, or raise NotImplementedError."""
    if competition not in _CONTRACTS:
        msg = (
            f"No submission contract registered for {competition!r}. "
            f"Known competitions: {sorted(_CONTRACTS)}. "
            f"Add a SubmissionContract to _CONTRACTS first."
        )
        raise NotImplementedError(msg)
    return _CONTRACTS[competition]


def validate_submission(df: pd.DataFrame, *, competition: str) -> None:
    """Validate a submission DataFrame against a registered contract.

    Raises ValueError on any mismatch.
    """
    contract = _contract_for(competition)
    cols = set(df.columns)

    required = {contract.id_column, contract.target_column}
    missing = required - cols
    if missing:
        msg = f"Submission for {competition!r} is missing columns: {sorted(missing)}"
        raise ValueError(msg)

    extra = cols - required
    if extra:
        msg = (
            f"Submission for {competition!r} has extra columns: {sorted(extra)}. "
            f"Only {sorted(required)} are allowed."
        )
        raise ValueError(msg)

    if len(df) != contract.n_rows:
        msg = (
            f"Submission for {competition!r} has wrong row count: "
            f"got {len(df)}, expected {contract.n_rows}"
        )
        raise ValueError(msg)

    target = df[contract.target_column]
    if target.isna().any():
        nan_count = int(target.isna().sum())
        msg = (
            f"Submission for {competition!r} has {nan_count} NaN in "
            f"{contract.target_column!r}"
        )
        raise ValueError(msg)

    if contract.binary_target:
        bad = set(target.unique()) - {0, 1}
        if bad:
            msg = (
                f"Submission for {competition!r} has non-binary values in "
                f"{contract.target_column!r}: {sorted(bad)}. Only 0 and 1 are allowed."
            )
            raise ValueError(msg)


# === Credentials ==========================================================


@dataclass(frozen=True, slots=True)
class Credentials:
    """A loaded Kaggle API token."""

    token: str
    token_path: Path

    def to_kaggle_json(self) -> str:
        """Format the token into the JSON shape kaggle CLI / kaggle.json expects.

        The Kaggle CLI accepts KAGGLE_API_TOKEN (raw) OR a kaggle.json with
        username+key. We emit the JSON form so that downstream tools can
        consume it via the standard kaggle.json contract.
        """
        return json.dumps({"username": "kaggle", "key": self.token})


_DEFAULT_TOKEN_PATH = Path.home() / ".kaggle" / "access_token"


def load_credentials(token_path: Path | None = None) -> Credentials:
    """Read a Kaggle token from disk. Enforce chmod 600.

    The token file stores ONLY the API key (one line). Username is implied
    by the authenticated Kaggle CLI context.

    Raises:
        FileNotFoundError: if the token file does not exist.
        PermissionError:  if the token file is readable by group/others.
    """
    path = (token_path or _DEFAULT_TOKEN_PATH).expanduser()
    if not path.exists():
        msg = (
            f"Kaggle token not found at {path}. "
            f"Run `kaggle-boost setup` or create it manually."
        )
        raise FileNotFoundError(msg)

    mode = path.stat().st_mode & 0o777
    if mode != 0o600:
        msg = (
            f"Kaggle token at {path} has mode {oct(mode)}; "
            f"required chmod 600. Fix with: chmod 600 {path}"
        )
        raise PermissionError(msg)

    token = path.read_text(encoding="utf-8").strip()
    return Credentials(token=token, token_path=path)


# === Ledger ===============================================================


def record_submission(
    *,
    ledger_path: Path,
    ts: str,
    competition: str,
    note: str,
    score: float | None = None,
    extra: dict[str, str | float | int | None] | None = None,
) -> None:
    """Append one entry to docs/ledger/submissions.jsonl (create if missing).

    The ledger is append-only — we never overwrite or rewrite history.
    """
    entry: dict[str, str | float | int | None] = {
        "ts": ts,
        "competition": competition,
        "note": note,
    }
    if score is not None:
        entry["score"] = score
    if extra:
        entry.update(extra)

    ledger_path.parent.mkdir(parents=True, exist_ok=True)
    with ledger_path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")
    logger.debug("Recorded submission to %s: %s", ledger_path, entry)


# === Subprocess wrapper (NOT unit-tested; CLI-side concern) ===============


def submit_via_cli(
    *,
    competition: str,
    csv_path: Path,
    message: str,
    credentials: Credentials,
    timeout: int = 60,
) -> subprocess.CompletedProcess[str]:
    """Shell out to `kaggle competitions submit`. Returns the CompletedProcess.

    Sets KAGGLE_API_TOKEN from the loaded credentials so the CLI uses
    the same auth path as our Python code.
    """
    cmd = [
        "kaggle",
        "competitions",
        "submit",
        "-c",
        competition,
        "-f",
        str(csv_path),
        "-m",
        message,
    ]
    logger.info("Running: %s", " ".join(cmd))
    import os

    env = {**os.environ, "KAGGLE_API_TOKEN": credentials.token}
    return subprocess.run(
        cmd,
        capture_output=True,
        text=True,
        timeout=timeout,
        env=env,
        check=False,
    )


__all__ = [
    "Credentials",
    "SubmissionContract",
    "load_credentials",
    "record_submission",
    "resolve_slug",
    "submit_via_cli",
    "validate_submission",
]
