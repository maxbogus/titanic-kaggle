"""Train an ensemble (LogReg + RandomForest + GradientBoosting) on Titanic
with engineered features.

Usage:
    uv run python scripts/train_titanic_ensembled.py

Public API:
    build_pipeline(random_state=0) -> Pipeline
    fit_and_predict(train, test, pipeline) -> (cv_accuracy, submission_df, fitted)
"""
from __future__ import annotations

import argparse
import json
import logging
import sys
from datetime import datetime
from pathlib import Path

import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import (
    GradientBoostingClassifier,
    RandomForestClassifier,
    VotingClassifier,
)
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score
from sklearn.model_selection import StratifiedKFold, cross_val_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

_REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(_REPO_ROOT / "src"))

from kaggle_boost.features_titanic import (  # noqa: E402
    add_engineered_columns,
    impute_age_by_group,
)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    stream=sys.stderr,
)
logger = logging.getLogger("train_titanic_ensembled")

DEFAULT_DATA = _REPO_ROOT / "data" / "raw" / "titanic"
DEFAULT_PRED = _REPO_ROOT / "predictions" / "submission.csv"
DEFAULT_ARTIFACTS = _REPO_ROOT / "ml" / "artifacts"

TARGET = "Survived"
ID_COL = "PassengerId"

# Final feature set after engineering.
NUMERIC_FEATURES = ["Pclass", "Age", "SibSp", "Parch", "Fare", "FamilySize", "FarePerPerson"]
CATEGORICAL_FEATURES = ["Sex", "Embarked", "Title", "Cabin_deck", "TicketPrefix"]
FEATURES = NUMERIC_FEATURES + CATEGORICAL_FEATURES


def prepare_features(
    train_raw: pd.DataFrame, test_raw: pd.DataFrame
) -> tuple[pd.DataFrame, pd.Series, pd.DataFrame, pd.DataFrame]:
    """Apply engineered columns + group Age imputation to train/test.

    Returns:
        (X_train, y_train, X_test, train_with_engineered)
        Caller should pull `ID_COL` from test_raw separately.
    """
    train_eng = add_engineered_columns(train_raw)
    test_eng = add_engineered_columns(test_raw)

    age_train, age_test = impute_age_by_group(train_eng, test_eng)
    train_eng["Age"] = age_train
    test_eng["Age"] = age_test

    # Embarked has 2 NaN in train; fill with mode for the ColumnTransformer to be safe.
    for df in (train_eng, test_eng):
        df["Embarked"] = df["Embarked"].fillna(df["Embarked"].mode().iloc[0])

    x_train = train_eng[FEATURES].copy()
    y_train = train_eng[TARGET].astype(int)
    x_test = test_eng[FEATURES].copy()

    # Cast categoricals to string so the OneHotEncoder handles them.
    for col in CATEGORICAL_FEATURES:
        x_train[col] = x_train[col].astype(str)
        x_test[col] = x_test[col].astype(str)

    return x_train, y_train, x_test, train_eng


def build_ensemble(random_state: int = 42) -> VotingClassifier:
    """Build a soft-voting ensemble: LogReg + RandomForest + GradientBoosting."""
    numeric_pipeline = Pipeline(
        steps=[
            ("impute", SimpleImputer(strategy="median")),
            ("scale", StandardScaler()),
        ]
    )
    categorical_pipeline = Pipeline(
        steps=[
            ("impute", SimpleImputer(strategy="most_frequent")),
            ("onehot", OneHotEncoder(handle_unknown="ignore")),
        ]
    )
    preprocess = ColumnTransformer(
        transformers=[
            ("num", numeric_pipeline, NUMERIC_FEATURES),
            ("cat", categorical_pipeline, CATEGORICAL_FEATURES),
        ]
    )

    logreg = LogisticRegression(max_iter=1000, random_state=random_state, solver="lbfgs")
    rf = RandomForestClassifier(
        n_estimators=500, max_depth=6, random_state=random_state, n_jobs=-1
    )
    gb = GradientBoostingClassifier(
        n_estimators=300, max_depth=3, random_state=random_state
    )

    ensemble = VotingClassifier(
        estimators=[("lr", logreg), ("rf", rf), ("gb", gb)],
        voting="soft",
    )
    return Pipeline(steps=[("preprocess", preprocess), ("clf", ensemble)])


def fit_and_predict(
    x_train: pd.DataFrame,
    y_train: pd.Series,
    x_test: pd.DataFrame,
    pipeline: Pipeline,
    *,
    n_splits: int = 5,
    random_state: int = 42,
) -> tuple[float, pd.DataFrame, Pipeline]:
    """5-fold CV → fit on full → predict test."""
    cv = StratifiedKFold(n_splits=n_splits, shuffle=True, random_state=random_state)
    scores = cross_val_score(pipeline, x_train, y_train, cv=cv, scoring="accuracy")
    cv_mean = float(scores.mean())
    cv_std = float(scores.std())
    logger.info("CV accuracy: %.4f ± %.4f (n_splits=%d)", cv_mean, cv_std, n_splits)

    pipeline.fit(x_train, y_train)
    train_pred = pipeline.predict(x_train)
    train_acc = accuracy_score(y_train, train_pred)
    logger.info("Train accuracy (sanity): %.4f", train_acc)

    test_pred = pipeline.predict(x_test).astype(int)
    submission_df = pd.DataFrame(
        {ID_COL: list(range(len(test_pred))), TARGET: test_pred}
    )
    return cv_mean, submission_df, pipeline


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", type=Path, default=DEFAULT_DATA)
    parser.add_argument(
        "--predictions-path", type=Path, default=DEFAULT_PRED,
        help=f"Output submission CSV (default: {DEFAULT_PRED})",
    )
    parser.add_argument(
        "--artifacts-dir", type=Path, default=DEFAULT_ARTIFACTS,
        help=f"Output artifact dir (default: {DEFAULT_ARTIFACTS})",
    )
    parser.add_argument("--random-state", type=int, default=42)
    parser.add_argument("--n-splits", type=int, default=5)
    args = parser.parse_args()

    train_raw = pd.read_csv(args.data_dir / "train.csv")
    test_raw = pd.read_csv(args.data_dir / "test.csv")
    logger.info("Loaded train=%d, test=%d", len(train_raw), len(test_raw))

    x_train, y_train, x_test, _ = prepare_features(train_raw, test_raw)

    pipeline = build_ensemble(random_state=args.random_state)
    cv_acc, submission_df, _fitted = fit_and_predict(
        x_train, y_train, x_test, pipeline,
        n_splits=args.n_splits,
        random_state=args.random_state,
    )

    # Use real PassengerId from test_raw, not sequential 0..n
    submission_df[ID_COL] = test_raw[ID_COL].values

    args.predictions_path.parent.mkdir(parents=True, exist_ok=True)
    submission_df.to_csv(args.predictions_path, index=False)
    logger.info("Wrote %s (%d rows)", args.predictions_path, len(submission_df))

    # Save artifact
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    artifact_dir = args.artifacts_dir / f"titanic_ensemble_{ts}"
    artifact_dir.mkdir(parents=True, exist_ok=True)

    metrics = {
        "model": "ensemble_v1",
        "competition": "titanic",
        "metric": "accuracy",
        "estimators": ["LogisticRegression", "RandomForestClassifier", "GradientBoostingClassifier"],
        "cv_accuracy": cv_acc,
        "n_splits": args.n_splits,
        "random_state": args.random_state,
        "n_train": len(train_raw),
        "n_features": len(FEATURES),
        "feature_names": FEATURES,
        "ts": ts,
    }
    (artifact_dir / "metrics.json").write_text(
        json.dumps(metrics, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    logger.info("Wrote %s/metrics.json", artifact_dir)

    active = args.artifacts_dir / "active.json"
    active.write_text(
        json.dumps(
            {
                "active": artifact_dir.name,
                "competition": "titanic",
                "model": "ensemble_v1",
                "cv_accuracy": cv_acc,
            },
            indent=2,
        ),
        encoding="utf-8",
    )
    logger.info("Updated active.json -> %s", artifact_dir.name)
    return 0


if __name__ == "__main__":
    sys.exit(main())
