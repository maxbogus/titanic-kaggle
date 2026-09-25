"""Pure helpers for Titanic v2: ticket-prefix bucketing and threshold tuning.

This module is the home of the small, unit-testable utilities used by
``scripts/train_titanic_v2.py``. Everything here is a pure function — no
DataFrame mutations, no I/O, no sklearn pipeline state. Higher-level
orchestration lives in the script.

Note: this module intentionally avoids importing from sklearn so that
``mypy --strict`` can type-check it without per-module
``ignore_missing_imports`` overrides for sklearn stubs.
"""
from __future__ import annotations

import numpy as np

__all__ = [
    "apply_threshold",
    "extract_ticket_prefix",
    "find_best_threshold",
]


def _accuracy_score(y_true: np.ndarray, y_pred: np.ndarray) -> float:
    """Tiny local re-implementation of ``sklearn.metrics.accuracy_score``."""
    y_true_arr = np.asarray(y_true).astype(int)
    y_pred_arr = np.asarray(y_pred).astype(int)
    if y_true_arr.shape != y_pred_arr.shape:
        raise ValueError(
            f"shape mismatch: y_true={y_true_arr.shape}, y_pred={y_pred_arr.shape}"
        )
    if y_true_arr.size == 0:
        return 0.0
    return float((y_true_arr == y_pred_arr).mean())


def extract_ticket_prefix(ticket: object) -> str:
    """Extract a stable categorical prefix from a Ticket string.

    The first whitespace-separated token. We do NOT strip ``.`` or ``/``
    within the token — keeping the original prefix spelling lets
    OneHotEncoder distinguish ``"PC"``, ``"A/5"``, ``"STON/O2."`` and
    ``"W./C."`` as separate buckets, which preserves more signal than
    aggressive normalisation.

    Rules:
        - None / NaN / empty string -> ``"NONE"``.
        - Purely numeric ticket (after strip) -> ``"NONE"``.
        - Otherwise: first whitespace-separated token.

    Examples:
        >>> extract_ticket_prefix("PC 17599")
        'PC'
        >>> extract_ticket_prefix("A/5 21171")
        'A/5'
        >>> extract_ticket_prefix("STON/O2. 3101282")
        'STON/O2.'
        >>> extract_ticket_prefix("113803")
        'NONE'
    """
    if ticket is None:
        return "NONE"
    # pandas NaN check (works for both float('nan') and np.nan).
    if isinstance(ticket, float) and np.isnan(ticket):
        return "NONE"
    if not isinstance(ticket, str):
        return "NONE"
    cleaned = ticket.strip()
    if not cleaned:
        return "NONE"
    # First whitespace-separated token is the candidate prefix.
    first_token = cleaned.split(maxsplit=1)[0]
    if first_token.isdigit():
        return "NONE"
    return first_token if first_token else "NONE"


def find_best_threshold(
    y_true: np.ndarray,
    oof_proba: np.ndarray,
    thresholds: np.ndarray | None = None,
) -> tuple[float, float]:
    """Find the threshold that maximises accuracy on OOF predictions.

    Args:
        y_true: shape ``(n,)``, binary labels in ``{0, 1}``.
        oof_proba: shape ``(n,)``, predicted probability of class 1 (OOF).
        thresholds: optional grid of candidate thresholds. If ``None``,
            uses ``np.arange(0.30, 0.70, 0.01)`` (step 0.01, 41 points).

    Returns:
        ``(best_threshold, best_accuracy)`` — ``best_threshold`` is the
        value from the grid that maximises
        ``_accuracy_score(y_true, oof_proba >= t)``.

    Notes:
        - The comparison uses ``>=`` so that ``proba == t`` is treated as
          class 1. This matches sklearn's default decision boundary and
          :func:`apply_threshold`.
        - On ties (same accuracy across multiple thresholds), the FIRST
          grid value in ascending order wins, which keeps the function
          deterministic across runs.
    """
    if thresholds is None:
        thresholds = np.arange(0.30, 0.70, 0.01)
    y_true_arr = np.asarray(y_true).astype(int)
    proba_arr = np.asarray(oof_proba, dtype=float)
    best_t = float(thresholds[0])
    best_acc = -1.0
    for t in thresholds:
        preds = (proba_arr >= float(t)).astype(int)
        acc = _accuracy_score(y_true_arr, preds)
        if acc > best_acc:
            best_acc = acc
            best_t = float(t)
    return best_t, best_acc


def apply_threshold(proba: np.ndarray, threshold: float) -> np.ndarray:
    """Convert a probability vector to 0/1 labels via ``proba >= threshold``.

    Using ``>=`` matches sklearn's default behaviour for the predict
    decision boundary (threshold == 0.5 -> class 1).
    """
    arr = np.asarray(proba, dtype=float)
    return (arr >= float(threshold)).astype(np.int64)


