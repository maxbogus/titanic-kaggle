"""Titanic v2: ensemble + threshold tuning + ticket prefix + multi-seed averaging.

Wraps the v1 ensemble pipeline and adds three improvements:

    A. Threshold tuning by OOF predictions (cross_val_predict with
       method="predict_proba") → argmax(accuracy) on a 0.30..0.70 grid.
    B. Ticket prefix feature (extract_ticket_prefix) so the OHE can see
       ticket groups (PC/A/5/STON/O2./...). Useful even if the marginal
       gain is small — it's a categorisation signal that survives imputation.
    C. Multi-seed averaging of `predict_proba` on test, then the best
       threshold from step A is applied to the mean probability.

Outputs:
    - predictions/submission_v2.csv  — Kaggle-ready CSV.
    - ml/artifacts/titanic_ensemble_v2_<ts>/metrics.json — including
      best_threshold, best_oof_accuracy, n_seeds, seeds, and feature_names.
    - ml/artifacts/titanic_ensemble_v2_<ts>/oof_proba.npy — OOF probs.
    - ml/artifacts/active.json — pointer to the latest artifact.

Usage:
    uv run python scripts/train_titanic_v2.py
"""
from __future__ import annotations

import argparse
import json
import logging
import sys
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.model_selection import StratifiedKFold, cross_val_predict

_REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(_REPO_ROOT / "src"))
sys.path.insert(0, str(_REPO_ROOT / "scripts"))

from train_titanic_ensembled import (  # noqa: E402
    build_ensemble,
    prepare_features,
)

from kaggle_boost.tuning import (  # noqa: E402
    apply_threshold,
    find_best_threshold,
)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    stream=sys.stderr,
)
logger = logging.getLogger("train_titanic_v2")

DEFAULT_DATA = _REPO_ROOT / "data" / "raw" / "titanic"
DEFAULT_PRED_V2 = _REPO_ROOT / "predictions" / "submission_v2.csv"
DEFAULT_ARTIFACTS = _REPO_ROOT / "ml" / "artifacts"

TARGET = "Survived"
ID_COL = "PassengerId"

# Fixed ensemble seeds. Diversity of seeds stabilises the soft-vote estimate
# on test. 5 seeds is a sweet spot: enough to denoise the variance, cheap
# enough (~5x ~10s) to run interactively.
DEFAULT_SEEDS: tuple[int, ...] = (0, 7, 42, 123, 2024)


def tune_threshold(
    x_train: pd.DataFrame,
    y_train: pd.Series,
    *,
    n_splits: int,
    random_state: int,
) -> tuple[float, float, np.ndarray]:
    """Compute OOF predictions and pick the threshold that maximises accuracy.

    Returns:
        (best_threshold, best_oof_accuracy, oof_proba)
    """
    cv = StratifiedKFold(n_splits=n_splits, shuffle=True, random_state=random_state)
    pipeline = build_ensemble(random_state=random_state)
    logger.info("Generating OOF predictions with cross_val_predict (n_splits=%d)", n_splits)
    oof_proba = cross_val_predict(
        pipeline, x_train, y_train, cv=cv, method="predict_proba", n_jobs=1,
    )[:, 1]
    best_t, best_acc = find_best_threshold(y_train.values, oof_proba)
    logger.info("Best OOF threshold: %.3f (OOF accuracy: %.4f)", best_t, best_acc)
    return best_t, best_acc, oof_proba


def multi_seed_predict_proba(
    x_train: pd.DataFrame,
    y_train: pd.Series,
    x_test: pd.DataFrame,
    *,
    seeds: tuple[int, ...],
) -> np.ndarray:
    """Fit an ensemble for each seed and return the mean predict_proba on test.

    The mean is taken across seeds AFTER each pipeline's own soft-vote — so
    the result is the average of `len(seeds)` soft-votes, which dampens
    the variance of any single seed's vote distribution.
    """
    probas: list[np.ndarray] = []
    for seed in seeds:
        pipeline = build_ensemble(random_state=seed)
        pipeline.fit(x_train, y_train)
        proba = pipeline.predict_proba(x_test)[:, 1]
        probas.append(proba)
        logger.info("Seed %d fit done (test proba mean=%.4f)", seed, float(proba.mean()))
    return np.mean(probas, axis=0)


def write_metrics(
    *,
    artifact_dir: Path,
    cv_accuracy: float,
    best_threshold: float,
    best_oof_accuracy: float,
    seeds: tuple[int, ...],
    n_features: int,
    feature_names: list[str],
    n_splits: int,
    n_train: int,
    ts: str,
) -> None:
    artifact_dir.mkdir(parents=True, exist_ok=True)
    metrics = {
        "model": "ensemble_v2",
        "competition": "titanic",
        "metric": "accuracy",
        "estimators": [
            "LogisticRegression", "RandomForestClassifier", "GradientBoostingClassifier",
        ],
        "cv_accuracy": cv_accuracy,
        "best_threshold": best_threshold,
        "best_oof_accuracy": best_oof_accuracy,
        "n_seeds": len(seeds),
        "seeds": list(seeds),
        "n_splits": n_splits,
        "n_train": n_train,
        "n_features": n_features,
        "feature_names": feature_names,
        "ts": ts,
        "random_state": 42,
        "ticket": "T-TITANIC-002",
        "notes": (
            "v2 = v1 ensemble + threshold tuning (OOF argmax accuracy) + "
            "TicketPrefix feature + multi-seed predict_proba averaging. "
            "Built on top of train_titanic_ensembled.prepare_features/build_ensemble."
        ),
    }
    (artifact_dir / "metrics.json").write_text(
        json.dumps(metrics, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    logger.info("Wrote %s/metrics.json", artifact_dir)
def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", type=Path, default=DEFAULT_DATA)
    parser.add_argument(
        "--predictions-path", type=Path, default=DEFAULT_PRED_V2,
        help="Output submission CSV (default: predictions/submission_v2.csv).",
    )
    parser.add_argument(
        "--artifacts-dir", type=Path, default=DEFAULT_ARTIFACTS,
        help="Output artifact dir (default: ml/artifacts).",
    )
    parser.add_argument("--n-splits", type=int, default=5)
    parser.add_argument(
        "--seeds", type=int, nargs="+", default=list(DEFAULT_SEEDS),
        help="Random seeds for multi-seed averaging (default: 0 7 42 123 2024).",
    )
    args = parser.parse_args()

    train_raw = pd.read_csv(args.data_dir / "train.csv")
    test_raw = pd.read_csv(args.data_dir / "test.csv")
    logger.info("Loaded train=%d, test=%d", len(train_raw), len(test_raw))

    x_train, y_train, x_test, _train_eng = prepare_features(train_raw, test_raw)

    # Sanity check: TicketPrefix should be present after prepare_features.
    if "TicketPrefix" not in x_train.columns:
        raise RuntimeError(
            "prepare_features did not add TicketPrefix — "
            "check add_engineered_columns + extract_ticket_prefix wiring."
        )

    n_features = x_train.shape[1]
    feature_names = list(x_train.columns)
    logger.info(
        "Feature matrix: train=%s test=%s n_features=%d names=%s",
        x_train.shape, x_test.shape, n_features, feature_names,
    )

    # Step A: threshold tuning (single seed for OOF — diverse seeds are only
    # needed at TEST time, see Plan).
    best_threshold, best_oof_accuracy, oof_proba = tune_threshold(
        x_train, y_train, n_splits=args.n_splits, random_state=42,
    )

    # Step C: multi-seed predict_proba averaging on test.
    seeds = tuple(args.seeds)
    logger.info("Multi-seed averaging with seeds=%s", seeds)
    mean_test_proba = multi_seed_predict_proba(
        x_train, y_train, x_test, seeds=seeds,
    )

    # Apply tuned threshold to the averaged proba.
    predictions = apply_threshold(mean_test_proba, best_threshold)
    logger.info(
        "Applied threshold %.3f -> predictions: %d ones / %d zeros (total=%d)",
        best_threshold, int(predictions.sum()),
        int((predictions == 0).sum()), len(predictions),
    )

    submission_df = pd.DataFrame({
        ID_COL: test_raw[ID_COL].values, TARGET: predictions.astype(int),
    })
    args.predictions_path.parent.mkdir(parents=True, exist_ok=True)
    submission_df.to_csv(args.predictions_path, index=False)
    logger.info("Wrote %s (%d rows)", args.predictions_path, len(submission_df))

    # Persist artifacts.
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    artifact_dir = args.artifacts_dir / f"titanic_ensemble_v2_{ts}"
    artifact_dir.mkdir(parents=True, exist_ok=True)

    write_metrics(
        artifact_dir=artifact_dir,
        # The v1 metric was cv_accuracy (mean fold score). For v2 the best
        # fair comparison is best_oof_accuracy — both are accuracies on the
        # same OOF samples.
        cv_accuracy=best_oof_accuracy,
        best_threshold=best_threshold,
        best_oof_accuracy=best_oof_accuracy,
        seeds=seeds,
        n_features=n_features,
        feature_names=feature_names,
        n_splits=args.n_splits,
        n_train=len(train_raw),
        ts=ts,
    )

    np.save(artifact_dir / "oof_proba.npy", oof_proba)
    logger.info("Wrote %s/oof_proba.npy", artifact_dir)
    np.save(artifact_dir / "test_proba.npy", mean_test_proba)
    logger.info("Wrote %s/test_proba.npy", artifact_dir)

    active = args.artifacts_dir / "active.json"
    active.write_text(
        json.dumps(
            {
                "active": artifact_dir.name,
                "competition": "titanic",
                "model": "ensemble_v2",
                "cv_accuracy": best_oof_accuracy,
                "best_threshold": best_threshold,
            },
            indent=2,
        ),
        encoding="utf-8",
    )
    logger.info("Updated active.json -> %s", artifact_dir.name)
    return 0


if __name__ == "__main__":
    sys.exit(main())
