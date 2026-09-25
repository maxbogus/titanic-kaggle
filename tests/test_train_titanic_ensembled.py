"""Smoke test for scripts/train_titanic_ensembled.py.

End-to-end pipeline validation against the real Titanic CSVs.
"""
from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd
import pytest

_REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(_REPO_ROOT / "scripts"))

from train_titanic_ensembled import (  # noqa: E402
    build_ensemble,
    fit_and_predict,
    prepare_features,
)

DATA_DIR = _REPO_ROOT / "data" / "raw" / "titanic"


@pytest.mark.unit
def test_ensembled_pipeline_produces_valid_submission(tmp_path: Path) -> None:
    train = pd.read_csv(DATA_DIR / "train.csv")
    test = pd.read_csv(DATA_DIR / "test.csv")

    x_train, y_train, x_test, _ = prepare_features(train, test)

    pipeline = build_ensemble(random_state=42)
    cv_acc, submission_df, fitted = fit_and_predict(
        x_train, y_train, x_test, pipeline, n_splits=5, random_state=42
    )

    # 1) CV accuracy must beat the previous baseline (~0.79)
    assert cv_acc > 0.80, (
        f"Ensemble CV accuracy {cv_acc:.4f} is below expected >0.80. "
        f"Did the engineered features break?"
    )

    # 2) Submission contract for Kaggle Titanic
    assert list(submission_df.columns) == ["PassengerId", "Survived"]
    assert len(submission_df) == 418, f"Expected 418 rows, got {len(submission_df)}"
    assert set(submission_df["Survived"].unique()).issubset({0, 1})
    assert submission_df["Survived"].isna().sum() == 0

    # 3) Engineered features present in x_train
    assert "Title" in x_train.columns
    assert "FamilySize" in x_train.columns
    assert "Cabin_deck" in x_train.columns
    assert "FarePerPerson" in x_train.columns

    # 4) No NaN left in numeric features (after impute)
    assert x_train["Age"].isna().sum() == 0, "Age should be imputed fully"

    # 5) Fitted pipeline has all 3 estimators
    assert hasattr(fitted, "named_steps")
    clf = fitted.named_steps["clf"]
    estimator_names = {name for name, _ in clf.estimators}
    assert estimator_names == {"lr", "rf", "gb"}
