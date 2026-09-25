"""Unit tests for kaggle_boost.tuning.

Pure-function tests — no I/O, no network. Functions operate on numpy arrays
passed in by the caller.

These tests verify the helpers used by train_titanic_v2:
    - extract_ticket_prefix: bucketing of Ticket strings into a stable set of
      categorical prefixes ("PC", "A/5", "STON/O", "NONE").
    - find_best_threshold: argmax(accuracy) over a grid of candidate thresholds,
      using OOF probabilities vs. true labels.
    - apply_threshold: convert a probability vector to 0/1 labels.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pytest

_REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(_REPO_ROOT / "src"))

from kaggle_boost.tuning import (  # noqa: E402
    apply_threshold,
    extract_ticket_prefix,
    find_best_threshold,
)

# === extract_ticket_prefix =================================================


@pytest.mark.unit
@pytest.mark.parametrize(
    "ticket,expected",
    [
        # Purely numeric tickets — bucket as NONE.
        ("113803", "NONE"),
        ("330911", "NONE"),
        # Alpha-prefix tickets — first whitespace-separated token is the
        # candidate prefix. Keep the original spelling (including '/' and
        # '.') so the OneHotEncoder can distinguish them as separate
        # buckets.
        ("PC 17599", "PC"),
        ("A/5 21171", "A/5"),
        ("STON/O2. 3101282", "STON/O2."),
        ("W./C. 6607", "W./C."),
        # Pure-numeric with extra spaces — still NONE after strip/split.
        ("  240276 ", "NONE"),
    ],
)
def test_extract_ticket_prefix_classifies_tickets(ticket: str, expected: str) -> None:
    assert extract_ticket_prefix(ticket) == expected


@pytest.mark.unit
@pytest.mark.parametrize(
    "ticket",
    [None, float("nan"), ""],
)
def test_extract_ticket_prefix_handles_missing(ticket: object) -> None:
    assert extract_ticket_prefix(ticket) == "NONE"


# === find_best_threshold ===================================================


@pytest.mark.unit
def test_find_best_threshold_returns_threshold_and_accuracy() -> None:
    """Synthetic well-separated problem: best_t in [0.3, 0.7], best_acc > 0.90.

    With 50% prevalence and a clear margin between classes, threshold around
    0.5 maximises accuracy, but with class clusters ~0.2 and ~0.8 the
    accuracy is identical across [0.3, 0.7] (everything in between classifies
    perfectly). We only assert that the function picks *some* threshold in
    the well-separated range, and that the accuracy is high.
    """
    rng = np.random.default_rng(0)
    y_true = np.concatenate([np.zeros(50, dtype=int), np.ones(50, dtype=int)])
    # Class 0 proba: ~0.2, Class 1 proba: ~0.8
    proba = np.concatenate([
        rng.normal(0.2, 0.05, 50).clip(0, 1),
        rng.normal(0.8, 0.05, 50).clip(0, 1),
    ])
    best_t, best_acc = find_best_threshold(y_true, proba)

    assert 0.30 <= best_t <= 0.70, f"Expected best_t in [0.3, 0.7], got {best_t}"
    assert best_acc >= 0.95, f"Expected near-perfect accuracy, got {best_acc}"


@pytest.mark.unit
def test_find_best_threshold_respects_class_imbalance() -> None:
    """With 30% prevalence, the OOF-optimal threshold should be in [0.3, 0.7]."""
    rng = np.random.default_rng(1)
    y_true = np.concatenate([np.zeros(70, dtype=int), np.ones(30, dtype=int)])
    # Calibrated proba: mean ~0.3 for class 0, mean ~0.7 for class 1.
    proba = np.concatenate([
        rng.normal(0.3, 0.1, 70).clip(0, 1),
        rng.normal(0.7, 0.1, 30).clip(0, 1),
    ])
    best_t, best_acc = find_best_threshold(y_true, proba)
    assert 0.30 <= best_t <= 0.70
    assert 0.0 < best_acc <= 1.0


@pytest.mark.unit
def test_find_best_threshold_constant_proba_returns_default() -> None:
    """Degenerate case: all proba equal, any threshold gives same accuracy
    equal to the larger-class prevalence. Function should still return a
    valid threshold in the grid and an accuracy in (0, 1]."""
    y_true = np.array([0, 0, 1, 1, 0], dtype=int)
    proba = np.full(5, 0.5)
    best_t, best_acc = find_best_threshold(y_true, proba)
    assert 0.30 <= best_t <= 0.70
    assert 0.0 < best_acc <= 1.0


@pytest.mark.unit
def test_find_best_threshold_accepts_custom_grid() -> None:
    y_true = np.array([0, 1, 0, 1, 0, 1], dtype=int)
    proba = np.array([0.2, 0.8, 0.4, 0.6, 0.1, 0.9])
    grid = np.array([0.3, 0.4, 0.5, 0.6, 0.7])
    best_t, _ = find_best_threshold(y_true, proba, thresholds=grid)
    assert best_t in grid


# === apply_threshold =======================================================


@pytest.mark.unit
def test_apply_threshold_converts_proba_to_binary() -> None:
    proba = np.array([0.1, 0.4, 0.5, 0.6, 0.9])
    out = apply_threshold(proba, threshold=0.5)
    assert list(out) == [0, 0, 1, 1, 1]
    assert out.dtype == np.int64 or out.dtype == int


@pytest.mark.unit
def test_apply_threshold_equal_to_threshold_is_one() -> None:
    """proba == threshold counts as 1 (matches sklearn >= behaviour)."""
    proba = np.array([0.499, 0.500, 0.501])
    out = apply_threshold(proba, threshold=0.5)
    assert list(out) == [0, 1, 1]


@pytest.mark.unit
def test_apply_threshold_returns_numpy_array() -> None:
    out = apply_threshold(np.array([0.2, 0.8]), threshold=0.5)
    assert isinstance(out, np.ndarray)
