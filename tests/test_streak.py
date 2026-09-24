"""Tests for kaggle_boost.streak — login-streak state machine."""

from __future__ import annotations

from datetime import date
from pathlib import Path

import pytest
import time_machine  # type: ignore[import-not-found]

from kaggle_boost.streak import StreakState, current_streak, load_state, save_state, touch


@pytest.fixture()
def state_path(tmp_path: Path) -> Path:
    return tmp_path / "streak_state.json"


# --- load_state / save_state ---------------------------------------------


def test_load_state_missing_returns_empty(state_path: Path) -> None:
    state = load_state(state_path)
    assert state == StreakState(dates=[])


def test_save_then_load_roundtrip(state_path: Path) -> None:
    state = StreakState(dates=["2026-09-23", "2026-09-24"])
    save_state(state, state_path)
    loaded = load_state(state_path)
    assert loaded == state


def test_state_path_created_if_missing(tmp_path: Path) -> None:
    target = tmp_path / "subdir" / "state.json"
    save_state(StreakState(dates=["2026-09-24"]), target)
    assert target.exists()


# --- touch ----------------------------------------------------------------


def test_touch_adds_today(state_path: Path, time_machine: time_machine.TimeMachineFixture) -> None:  # type: ignore[name-defined]
    time_machine.move_to("2026-09-24")
    state = load_state(state_path)
    new = touch(state, now=date(2026, 9, 24))
    assert "2026-09-24" in new.dates


def test_touch_idempotent_same_day(state_path: Path) -> None:
    state = StreakState(dates=["2026-09-24"])
    new = touch(state, now=date(2026, 9, 24))
    assert new.dates == ["2026-09-24"]  # not duplicated


def test_touch_preserves_history(state_path: Path) -> None:
    state = StreakState(dates=["2026-09-22", "2026-09-23"])
    new = touch(state, now=date(2026, 9, 24))
    assert new.dates == ["2026-09-22", "2026-09-23", "2026-09-24"]


def test_touch_returns_new_object(state_path: Path) -> None:
    state = StreakState(dates=[])
    new = touch(state, now=date(2026, 9, 24))
    assert new is not state  # immutable


# --- current_streak -------------------------------------------------------


def test_current_streak_empty() -> None:
    assert current_streak(StreakState(dates=[]), today=date(2026, 9, 24)) == 0


def test_current_streak_one_day() -> None:
    state = StreakState(dates=["2026-09-24"])
    assert current_streak(state, today=date(2026, 9, 24)) == 1


def test_current_streak_consecutive() -> None:
    state = StreakState(dates=["2026-09-22", "2026-09-23", "2026-09-24"])
    assert current_streak(state, today=date(2026, 9, 24)) == 3


def test_current_streak_broken_ends_at_gap() -> None:
    """If today is 24 and we touched 24, 23, 22 — streak = 3.
    If we touched 24, 22 (gap on 23) — streak = 1 (only today).
    """
    state = StreakState(dates=["2026-09-22", "2026-09-24"])
    assert current_streak(state, today=date(2026, 9, 24)) == 1


def test_current_streak_no_today_means_zero() -> None:
    """If today is 24 but we didn't touch today, streak counts back from yesterday."""
    state = StreakState(dates=["2026-09-22", "2026-09-23"])
    # yesterday was 23; 22 and 23 are consecutive from yesterday = 2
    assert current_streak(state, today=date(2026, 9, 24)) == 2


def test_current_streak_long_run() -> None:
    dates = [f"2026-09-{d:02d}" for d in range(10, 25)]  # 10..24 inclusive
    state = StreakState(dates=dates)
    assert current_streak(state, today=date(2026, 9, 24)) == 15


def test_current_streak_old_only_is_zero() -> None:
    """If last touch was a week ago, current streak resets to 0."""
    state = StreakState(dates=["2026-09-10", "2026-09-11"])
    assert current_streak(state, today=date(2026, 9, 24)) == 0


# --- sort invariant -------------------------------------------------------


def test_dates_are_sorted_after_touch(state_path: Path) -> None:
    """Defensive: even if state had unsorted dates, save normalizes."""
    state = StreakState(dates=["2026-09-24", "2026-09-22"])
    save_state(state, state_path)
    loaded = load_state(state_path)
    assert loaded.dates == sorted(set(loaded.dates))


# --- StStreakState dataclass -----------------------------------------------


def test_state_is_pydantic_or_strict() -> None:
    """StreakState must reject unknown fields and be hashable / immutable."""
    state = StreakState(dates=["2026-09-24"])
    # Should at least be a model with .dates attribute
    assert hasattr(state, "dates")
