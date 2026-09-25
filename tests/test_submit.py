"""Unit tests for kaggle_boost.submit.

Subprocess interactions (`kaggle competitions submit`) are NOT mocked here;
they live on the actual `make submit` call.
"""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
import pytest

from kaggle_boost.submit import (
    Credentials,
    load_credentials,
    record_submission,
    resolve_slug,
    validate_submission,
)

# === resolve_slug ==========================================================


@pytest.mark.unit
def test_resolve_slug_titanic_passes_through() -> None:
    assert resolve_slug("titanic") == "titanic"


@pytest.mark.unit
def test_resolve_slug_strips_uppercase() -> None:
    assert resolve_slug("Titanic") == "titanic"


@pytest.mark.unit
def test_resolve_slug_unknown_falls_back_to_input() -> None:
    assert resolve_slug("unknown-competition-xyz") == "unknown-competition-xyz"


# === validate_submission ====================================================


@pytest.fixture
def valid_titanic_submission(tmp_path: Path) -> Path:
    p = tmp_path / "submission.csv"
    pd.DataFrame(
        {"PassengerId": list(range(892, 892 + 418)), "Survived": [0] * 209 + [1] * 209}
    ).to_csv(p, index=False)
    return p


@pytest.mark.unit
def test_validate_submission_accepts_valid_titanic_csv(
    valid_titanic_submission: Path,
) -> None:
    df = pd.read_csv(valid_titanic_submission)
    validate_submission(df, competition="titanic")


@pytest.mark.unit
def test_validate_submission_rejects_wrong_row_count(tmp_path: Path) -> None:
    p = tmp_path / "submission.csv"
    pd.DataFrame({"PassengerId": [1, 2], "Survived": [0, 1]}).to_csv(p, index=False)
    df = pd.read_csv(p)
    with pytest.raises(ValueError, match="row count"):
        validate_submission(df, competition="titanic")


@pytest.mark.unit
def test_validate_submission_rejects_missing_columns(tmp_path: Path) -> None:
    p = tmp_path / "submission.csv"
    pd.DataFrame(
        {"PassengerId": list(range(892, 892 + 418)), "WrongColumn": [0] * 418}
    ).to_csv(p, index=False)
    df = pd.read_csv(p)
    with pytest.raises(ValueError, match="missing"):
        validate_submission(df, competition="titanic")


@pytest.mark.unit
def test_validate_submission_rejects_extra_columns(tmp_path: Path) -> None:
    p = tmp_path / "submission.csv"
    pd.DataFrame(
        {
            "PassengerId": list(range(892, 892 + 418)),
            "Survived": [0] * 418,
            "ExtraColumn": ["x"] * 418,
        }
    ).to_csv(p, index=False)
    df = pd.read_csv(p)
    with pytest.raises(ValueError, match="extra"):
        validate_submission(df, competition="titanic")


@pytest.mark.unit
def test_validate_submission_rejects_non_binary_values(tmp_path: Path) -> None:
    df = pd.DataFrame(
        {
            "PassengerId": list(range(892, 892 + 418)),
            "Survived": [2] * 418,
        }
    )
    with pytest.raises(ValueError, match="binary"):
        validate_submission(df, competition="titanic")


@pytest.mark.unit
def test_validate_submission_rejects_nan_values() -> None:
    df = pd.DataFrame(
        {
            "PassengerId": list(range(892, 892 + 418)),
            "Survived": [None] + [0] * 417,
        }
    )
    with pytest.raises(ValueError, match="NaN"):
        validate_submission(df, competition="titanic")


# === load_credentials ======================================================


@pytest.mark.unit
def test_load_credentials_reads_token_file(tmp_path: Path) -> None:
    token_path = tmp_path / "access_token"
    token_path.write_text("dummy-token-content\n")
    token_path.chmod(0o600)

    creds = load_credentials(token_path)
    assert isinstance(creds, Credentials)
    assert creds.token == "dummy-token-content"
    assert creds.token_path == token_path


@pytest.mark.unit
def test_load_credentials_rejects_world_readable(tmp_path: Path) -> None:
    token_path = tmp_path / "access_token"
    token_path.write_text("dummy-token-content\n")
    token_path.chmod(0o644)

    with pytest.raises(PermissionError, match="chmod 600"):
        load_credentials(token_path)


@pytest.mark.unit
def test_load_credentials_missing_file_raises(tmp_path: Path) -> None:
    with pytest.raises(FileNotFoundError):
        load_credentials(tmp_path / "does-not-exist")


# === record_submission =====================================================


@pytest.mark.unit
def test_record_submission_appends_jsonl(tmp_path: Path) -> None:
    ledger = tmp_path / "submissions.jsonl"

    record_submission(
        ledger_path=ledger,
        ts="2026-09-24T18:55:00Z",
        competition="titanic",
        note="first baseline",
        score=0.784,
    )

    assert ledger.exists()
    lines = ledger.read_text(encoding="utf-8").strip().splitlines()
    assert len(lines) == 1
    entry = json.loads(lines[0])
    assert entry["competition"] == "titanic"
    assert entry["score"] == 0.784
    assert entry["note"] == "first baseline"
    assert "ts" in entry


@pytest.mark.unit
def test_record_submission_appends_multiple_entries(tmp_path: Path) -> None:
    ledger = tmp_path / "submissions.jsonl"

    for i in range(3):
        record_submission(
            ledger_path=ledger,
            ts=f"2026-09-24T18:5{i}:00Z",
            competition="titanic",
            note=f"attempt-{i}",
            score=0.7 + 0.01 * i,
        )

    lines = ledger.read_text(encoding="utf-8").strip().splitlines()
    assert len(lines) == 3
    notes = [json.loads(line)["note"] for line in lines]
    assert notes == ["attempt-0", "attempt-1", "attempt-2"]
