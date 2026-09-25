"""Train a LogReg baseline on Titanic and write predictions/submission.csv.

Public API:
    build_pipeline(random_state=0) -> Pipeline
    fit_and_predict(train, test, pipeline) -> (cv_accuracy, submission_df, model)
    main() -> int (CLI)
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
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score
from sklearn.model_selection import StratifiedKFold, cross_val_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    stream=sys.stderr,
)
logger = logging.getLogger("train_titanic_baseline")

REPO_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_DATA = REPO_ROOT / "data" / "raw" / "titanic"
DEFAULT_PRED = REPO_ROOT / "predictions" / "submission.csv"
DEFAULT_ARTIFACTS = REPO_ROOT / "ml" / "artifacts"

NUMERIC_FEATURES = ["Pclass", "Age", "SibSp", "Parch", "Fare"]
CATEGORICAL_FEATURES = ["Sex", "Embarked"]
FEATURES = NUMERIC_FEATURES + CATEGORICAL_FEATURES
TARGET = "Survived"
ID_COL = "PassengerId"


def build_pipeline(random_state: int = 42) -> Pipeline:
    """Build a scikit-learn Pipeline: impute → encode → scale → LogReg.

    Returns a fresh pipeline every call (so random_state is reproducible).
    """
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
    return Pipeline(
        steps=[
            ("preprocess", preprocess),
            (
                "clf",
                LogisticRegression(
                    max_iter=1000,
                    random_state=random_state,
                    solver="lbfgs",
                ),
            ),
        ]
    )


def fit_and_predict(
    train: pd.DataFrame,
    test: pd.DataFrame,
    pipeline: Pipeline,
    *,
    n_splits: int = 5,
    random_state: int = 42,
) -> tuple[float, pd.DataFrame, Pipeline]:
    """Run 5-fold CV on train, then fit on full train and predict test.

    Returns:
        (cv_accuracy, submission_df, fitted_pipeline)
        where submission_df has columns [PassengerId, Survived] with integer 0/1.
    """
    x_train = train[FEATURES]
    y_train = train[TARGET]
    x_test = test[FEATURES]

    cv = StratifiedKFold(n_splits=n_splits, shuffle=True, random_state=random_state)
    scores = cross_val_score(pipeline, x_train, y_train, cv=cv, scoring="accuracy")
    cv_mean = float(scores.mean())
    cv_std = float(scores.std())
    logger.info("CV accuracy: %.4f ± %.4f (n_splits=%d)", cv_mean, cv_std, n_splits)

    pipeline.fit(x_train, y_train)
    train_pred = pipeline.predict(x_train)
    train_acc = accuracy_score(y_train, train_pred)
    logger.info("Train accuracy (full-fit sanity check): %.4f", train_acc)

    test_pred = pipeline.predict(x_test).astype(int)
    submission_df = pd.DataFrame({ID_COL: test[ID_COL].values, TARGET: test_pred})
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

    train = pd.read_csv(args.data_dir / "train.csv")
    test = pd.read_csv(args.data_dir / "test.csv")
    logger.info("Loaded train=%d, test=%d", len(train), len(test))

    pipeline = build_pipeline(random_state=args.random_state)
    cv_acc, submission_df, _fitted = fit_and_predict(
        train, test, pipeline,
        n_splits=args.n_splits,
        random_state=args.random_state,
    )

    # Save submission
    args.predictions_path.parent.mkdir(parents=True, exist_ok=True)
    submission_df.to_csv(args.predictions_path, index=False)
    logger.info("Wrote %s (%d rows)", args.predictions_path, len(submission_df))

    # Save artifact (matching the contract from evehicle_pred)
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    artifact_dir = args.artifacts_dir / f"titanic_baseline_{ts}"
    artifact_dir.mkdir(parents=True, exist_ok=True)

    metrics = {
        "model": "logreg_baseline",
        "competition": "titanic",
        "metric": "accuracy",
        "cv_accuracy": cv_acc,
        "n_splits": args.n_splits,
        "random_state": args.random_state,
        "n_train": len(train),
        "n_features": len(FEATURES),
        "feature_names": FEATURES,
        "ts": ts,
    }
    (artifact_dir / "metrics.json").write_text(
        json.dumps(metrics, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    logger.info("Wrote %s/metrics.json", artifact_dir)

    # Update active.json pointer (matches evehicle_pred contract)
    active = args.artifacts_dir / "active.json"
    active.write_text(
        json.dumps(
            {"active": artifact_dir.name, "competition": "titanic", "cv_accuracy": cv_acc},
            indent=2,
        ),
        encoding="utf-8",
    )
    logger.info("Updated active.json -> %s", artifact_dir.name)
    return 0


if __name__ == "__main__":
    sys.exit(main())
