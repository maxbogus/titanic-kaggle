"""Login-streak state machine.

Single source of truth for tracking consecutive Kaggle logins.

Public API:
    StreakState       - pydantic model: { dates: list[YYYY-MM-DD] }
    load_state(path)  - read state from JSON file (empty if missing)
    save_state(state, path) - write state to JSON file (atomic-ish)
    touch(state, now) - mark a login on `now`, return new state (idempotent per day)
    current_streak(state, today) - how many days of consecutive login ending at/before today
"""

from __future__ import annotations

import json
import logging
from datetime import date, timedelta
from pathlib import Path

from pydantic import BaseModel, Field, field_validator

logger = logging.getLogger(__name__)

_DATE_FMT = "%Y-%m-%d"


class StreakState(BaseModel):
    """Append-only-ish list of login dates.

    Invariants:
        - dates are ISO 8601 (YYYY-MM-DD)
        - dates are unique
        - dates are sorted ascending
    """

    dates: list[str] = Field(default_factory=list)

    @field_validator("dates")
    @classmethod
    def _normalize(cls, v: list[str]) -> list[str]:
        # validate format + sort + dedupe
        parsed: list[date] = []
        for s in v:
            try:
                parsed.append(date.fromisoformat(s))
            except ValueError as exc:
                msg = f"Invalid date in streak state: {s!r}"
                raise ValueError(msg) from exc
        parsed = sorted(set(parsed))
        return [d.strftime(_DATE_FMT) for d in parsed]


def load_state(path: Path) -> StreakState:
    """Read state from JSON. Returns empty StreakState if file missing."""
    if not path.exists():
        logger.debug("streak state file missing at %s; returning empty", path)
        return StreakState()
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        logger.warning("streak state at %s is corrupt; resetting", path)
        return StreakState()
    return StreakState.model_validate(raw)


def save_state(state: StreakState, path: Path) -> None:
    """Write state to JSON. Creates parent dirs."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(state.model_dump_json(indent=2) + "\n", encoding="utf-8")
    logger.debug("streak state saved to %s", path)


def touch(state: StreakState, now: date) -> StreakState:
    """Mark a login on `now`. Returns a new StreakState (idempotent per day)."""
    today_str = now.strftime(_DATE_FMT)
    if today_str in state.dates:
        return state
    return StreakState(dates=[*state.dates, today_str])


def current_streak(state: StreakState, today: date) -> int:
    """Length of consecutive-login streak ending at or just before `today`.

    Rules:
        - If today is touched: count back day-by-day while consecutive.
        - If today is NOT touched: count back from yesterday (today's gap doesn't kill it yet).
        - If most recent touch is > 1 day before today: streak is 0.
    """
    if not state.dates:
        return 0

    touched = {date.fromisoformat(d) for d in state.dates}
    # anchor = the day from which we start counting backwards.
    # If today was touched, anchor = today. Otherwise anchor = today - 1.
    anchor = today if today in touched else today - timedelta(days=1)

    if anchor not in touched:
        return 0

    count = 0
    cursor = anchor
    while cursor in touched:
        count += 1
        cursor = cursor - timedelta(days=1)
    return count


__all__ = [
    "StreakState",
    "current_streak",
    "load_state",
    "save_state",
    "touch",
]
