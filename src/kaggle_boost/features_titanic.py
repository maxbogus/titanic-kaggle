"""Pure functions for Titanic feature engineering."""
from __future__ import annotations

import re

import numpy as np
import pandas as pd

from kaggle_boost.tuning import extract_ticket_prefix as _extract_ticket_prefix

# Canonical titles seen in the Titanic dataset.
_KNOWN_TITLES: set[str] = {"Mr", "Mrs", "Miss", "Master"}

_TITLE_RE = re.compile(r",\s*([A-Za-z]+)\.")


def extract_title(name: object) -> str:
    """Extract a title from a passenger's full name.

    Recognises Mr / Mrs / Miss / Master. Anything else (Dr, Rev, Don, Dona,
    Major, Col, Capt, ... or empty) is bucketed as "Rare".

    Examples:
        >>> extract_title("Braund, Mr. Owen Harris")
        'Mr'
        >>> extract_title("Smith, Dr. John")
        'Rare'
    """
    if not isinstance(name, str) or not name:
        return "Rare"
    match = _TITLE_RE.search(name)
    if match is None:
        return "Rare"
    title = match.group(1)
    return title if title in _KNOWN_TITLES else "Rare"


def family_size(sibsp: int, parch: int) -> int:
    """SibSp + Parch + 1 (counting the passenger themselves)."""
    return int(sibsp) + int(parch) + 1


def is_alone(sibsp: int, parch: int) -> bool:
    """True iff the passenger has no relatives aboard."""
    return family_size(sibsp, parch) == 1


def cabin_deck(cabin: object) -> str:
    """Extract deck letter from a Cabin value, or 'U' for unknown.

    Titanic cabins look like "C85", "C23 C25 C27" (multiple), or are NaN.
    The deck letter (first character) correlates with passenger class and
    proximity to lifeboats.
    """
    if cabin is None or (isinstance(cabin, float) and np.isnan(cabin)):
        return "U"
    if not isinstance(cabin, str) or not cabin:
        return "U"
    return cabin[0].upper()


def extract_ticket_prefix(ticket: object) -> str:
    """Public re-export of :func:`kaggle_boost.tuning.extract_ticket_prefix`.

    See that function for behaviour and examples.
    """
    return _extract_ticket_prefix(ticket)


def add_engineered_columns(df: pd.DataFrame) -> pd.DataFrame:
    """Return a copy of `df` with engineered columns added.

    New columns:
        Title         - extract_title(Name)
        FamilySize    - SibSp + Parch + 1
        IsAlone       - FamilySize == 1
        Cabin_deck    - first letter of Cabin, "U" for unknown
        FarePerPerson - Fare / max(FamilySize, 1)
        TicketPrefix  - first whitespace-separated token of Ticket, or
                        "NONE" for missing/purely-numeric tickets. Sits
                        in the categorical bucket and is later one-hot
                        encoded.

    The input DataFrame is NOT mutated.
    """
    out = df.copy()
    if "Name" in out.columns:
        out["Title"] = out["Name"].map(extract_title).astype("string")
    if {"SibSp", "Parch"}.issubset(out.columns):
        sibsp = out["SibSp"].astype(int)
        parch = out["Parch"].astype(int)
        out["FamilySize"] = (sibsp + parch + 1).astype(int)
        out["IsAlone"] = (out["FamilySize"] == 1).astype(int)
    if "Cabin" in out.columns:
        out["Cabin_deck"] = out["Cabin"].map(cabin_deck).astype("string")
    if {"Fare", "FamilySize"}.issubset(out.columns):
        family = out["FamilySize"].clip(lower=1)
        out["FarePerPerson"] = (out["Fare"].astype(float) / family).astype(float)
    if "Ticket" in out.columns:
        out["TicketPrefix"] = out["Ticket"].map(extract_ticket_prefix).astype("string")
    return out


def impute_age_by_group(
    train: pd.DataFrame, test: pd.DataFrame
) -> tuple[pd.Series, pd.Series]:
    """Impute NaN Age using median of (Title, Pclass) buckets from `train`.

    Algorithm:
        1. Compute median Age per (Title, Pclass) bucket on train.
        2. For each row in train/test with NaN Age, fill with its bucket median.
        3. If a row's bucket is missing from train, fall back to the GLOBAL
           median of train Age.

    Returns:
        (age_train, age_test) — Series aligned to the original indices.
    """
    if "Age" not in train.columns or "Age" not in test.columns:
        raise KeyError("Both train and test must have an 'Age' column")

    global_median = float(train["Age"].median())
    bucket_medians = (
        train.groupby(["Title", "Pclass"], dropna=False)["Age"].median().to_dict()
    )

    def _fill(df: pd.DataFrame) -> pd.Series:
        out = df["Age"].copy()
        nan_mask = out.isna()
        if nan_mask.any():
            keys = list(zip(df.loc[nan_mask, "Title"], df.loc[nan_mask, "Pclass"], strict=True))
            fills = pd.Series(
                [bucket_medians.get(k, global_median) for k in keys],
                index=out.index[nan_mask],
                dtype=float,
            )
            out.loc[nan_mask] = fills
        return out

    return _fill(train), _fill(test)


__all__ = [
    "add_engineered_columns",
    "cabin_deck",
    "extract_ticket_prefix",
    "extract_title",
    "family_size",
    "impute_age_by_group",
    "is_alone",
]
