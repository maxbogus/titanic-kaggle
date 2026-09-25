"""Smoke test for scripts/train_titanic_baseline.py.

The full pipeline takes ~1s on real Titanic data, so we just exercise it
end-to-end on the actual files. This catches:
- Import errors
- Pipeline shape mismatch (train/test column drift)
- Submission contract violations (418 rows, [PassengerId, Survived] binary)
"""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd
import pytest

# bootstrap scripts/
_REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(_REPO_ROOT / "scripts"))

from train_titanic_baseline import build_pipeline, fit_and_predict  # noqa: E402

DATA_DIR = _REPO_ROOT / "data" / "raw" / "titanic"


@pytest.mark.unit
def test_baseline_pipeline_produces_valid_submission(tmp_path: Path) -> None:
    train = pd.read_csv(DATA_DIR / "train.csv")
    test = pd.read_csv(DATA_DIR / "test.csv")

    pipeline = build_pipeline(random_state=42)
    cv_acc, submission_df, fitted = fit_and_predict(
        train, test, pipeline, n_splits=5, random_state=42
    )

    # 1) CV accuracy must beat naive baseline (~0.62 = majority class)
    assert cv_acc > 0.65, f"CV accuracy {cv_acc:.4f} is too low (expected > 0.65)"

    # 2) Submission contract for Kaggle Titanic
    assert list(submission_df.columns) == ["PassengerId", "Survived"]
    assert len(submission_df) == 418, f"Expected 418 rows, got {len(submission_df)}"
    assert set(submission_df["Survived"].unique()).issubset({0, 1}), (
        f"Survived must be {{0, 1}}, got {set(submission_df['Survived'].unique())}"
    )
    assert submission_df["Survived"].isna().sum() == 0

    # 3) PassengerId matches test order exactly
    assert (submission_df["PassengerId"].values == test["PassengerId"].values).all()

    # 4) Pipeline was actually fitted (sklearn attribute check)
    assert hasattr(fitted, "named_steps")
    assert "clf" in fitted.named_steps

    # 5) Round-trip write+read preserves shape (mimics the CLI flow)
    out_path = tmp_path / "submission.csv"
    submission_df.to_csv(out_path, index=False)
    reloaded = pd.read_csv(out_path)
    assert len(reloaded) == 418
    assert list(reloaded.columns) == ["PassengerId", "Survived"]
