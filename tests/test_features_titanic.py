"""Unit tests for kaggle_boost.features_titanic.

These are pure-function tests — no I/O, no network. Functions operate on
pandas DataFrames / Series passed in by the caller.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from kaggle_boost.features_titanic import (
    add_engineered_columns,
    cabin_deck,
    extract_title,
    family_size,
    impute_age_by_group,
    is_alone,
)

# === extract_title =========================================================


@pytest.mark.unit
@pytest.mark.parametrize(
    "name,expected",
    [
        ("Braund, Mr. Owen Harris", "Mr"),
        ("Cumings, Mrs. John Bradley (Florence Briggs Thayer)", "Mrs"),
        ("Heikkinen, Miss. Laina", "Miss"),
        ("Futrelle, Master. Jacques Heath", "Master"),
        ("Smith, Dr. John", "Rare"),
        ("Uruchurtu, Don. Manuel E", "Rare"),
        ("Oliva y Ocana, Dona. Fermina", "Rare"),
        ("Rev. Mr. John Smith", "Rare"),
    ],
)
def test_extract_title_recognises_known_titles(name: str, expected: str) -> None:
    assert extract_title(name) == expected


@pytest.mark.unit
def test_extract_title_handles_empty_string() -> None:
    assert extract_title("") == "Rare"


# === family_size + is_alone ================================================


@pytest.mark.unit
def test_family_size_zero_family() -> None:
    assert family_size(0, 0) == 1


@pytest.mark.unit
def test_family_size_combined() -> None:
    assert family_size(sibsp=2, parch=1) == 4
    assert family_size(sibsp=1, parch=3) == 5


@pytest.mark.unit
def test_is_alone_true_when_no_family() -> None:
    assert is_alone(0, 0) is True


@pytest.mark.unit
def test_is_alone_false_when_has_family() -> None:
    assert is_alone(1, 0) is False
    assert is_alone(0, 2) is False
    assert is_alone(2, 3) is False


# === cabin_deck ============================================================


@pytest.mark.unit
@pytest.mark.parametrize(
    "cabin,expected",
    [
        ("C85", "C"),
        ("C23 C25 C27", "C"),
        ("G6", "G"),
        ("T", "T"),
    ],
)
def test_cabin_deck_takes_first_letter(cabin: str, expected: str) -> None:
    assert cabin_deck(cabin) == expected


@pytest.mark.unit
def test_cabin_deck_unknown_for_nan() -> None:
    assert cabin_deck(np.nan) == "U"
    assert cabin_deck(None) == "U"


# === add_engineered_columns ================================================


@pytest.fixture
def tiny_passengers() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "PassengerId": [1, 2, 3, 4],
            "Name": [
                "Braund, Mr. Owen Harris",
                "Cumings, Mrs. John Bradley",
                "Heikkinen, Miss. Laina",
                "Smith, Dr. John",
            ],
            "Sex": ["male", "female", "female", "male"],
            "Age": [22.0, 38.0, 26.0, np.nan],
            "SibSp": [1, 1, 0, 0],
            "Parch": [0, 0, 0, 0],
            "Fare": [7.25, 71.2833, 7.925, 8.05],
            "Cabin": [np.nan, "C85", np.nan, "E46"],
            "Embarked": ["S", "C", "S", "S"],
        }
    )


@pytest.mark.unit
def test_add_engineered_columns_creates_title(tiny_passengers: pd.DataFrame) -> None:
    out = add_engineered_columns(tiny_passengers)
    assert "Title" in out.columns
    assert list(out["Title"]) == ["Mr", "Mrs", "Miss", "Rare"]


@pytest.mark.unit
def test_add_engineered_columns_creates_family_size(tiny_passengers: pd.DataFrame) -> None:
    out = add_engineered_columns(tiny_passengers)
    assert "FamilySize" in out.columns
    assert list(out["FamilySize"]) == [2, 2, 1, 1]


@pytest.mark.unit
def test_add_engineered_columns_creates_is_alone(tiny_passengers: pd.DataFrame) -> None:
    out = add_engineered_columns(tiny_passengers)
    assert "IsAlone" in out.columns
    assert list(out["IsAlone"].astype(bool)) == [False, False, True, True]


@pytest.mark.unit
def test_add_engineered_columns_creates_cabin_deck(tiny_passengers: pd.DataFrame) -> None:
    out = add_engineered_columns(tiny_passengers)
    assert "Cabin_deck" in out.columns
    assert list(out["Cabin_deck"]) == ["U", "C", "U", "E"]


@pytest.mark.unit
def test_add_engineered_columns_creates_fare_per_person(tiny_passengers: pd.DataFrame) -> None:
    out = add_engineered_columns(tiny_passengers)
    assert "FarePerPerson" in out.columns
    assert out["FarePerPerson"].iloc[0] == pytest.approx(7.25 / 2)
    assert out["FarePerPerson"].iloc[1] == pytest.approx(71.2833 / 2)
    assert out["FarePerPerson"].iloc[2] == pytest.approx(7.925 / 1)
    assert out["FarePerPerson"].iloc[3] == pytest.approx(8.05 / 1)


@pytest.mark.unit
def test_add_engineered_columns_creates_ticket_prefix(tiny_passengers: pd.DataFrame) -> None:
    """Ticket prefix: 'A/5 ...' -> 'A/5', 'PC ...' -> 'PC', numeric -> 'NONE'."""
    df = tiny_passengers.copy()
    df["Ticket"] = ["A/5 21171", "PC 17599", "113803", "STON/O2. 3101282"]
    out = add_engineered_columns(df)
    assert "TicketPrefix" in out.columns
    assert list(out["TicketPrefix"]) == ["A/5", "PC", "NONE", "STON/O2."]


@pytest.mark.unit
def test_add_engineered_columns_does_not_mutate_input(tiny_passengers: pd.DataFrame) -> None:
    before = tiny_passengers.copy()
    _ = add_engineered_columns(tiny_passengers)
    pd.testing.assert_frame_equal(tiny_passengers, before)


# === impute_age_by_group ===================================================


@pytest.mark.unit
def test_impute_age_by_group_fills_nans() -> None:
    train = pd.DataFrame(
        {
            "Age": [22.0, 38.0, 26.0, 35.0, 40.0],
            "Title": ["Mr", "Mrs", "Miss", "Mr", "Mr"],
            "Pclass": [3, 1, 3, 1, 1],
        }
    )
    test = pd.DataFrame(
        {"Age": [np.nan, np.nan], "Title": ["Mr", "Miss"], "Pclass": [1, 3]}
    )
    age_train, age_test = impute_age_by_group(train, test)
    assert list(age_train) == [22.0, 38.0, 26.0, 35.0, 40.0]
    assert age_test.iloc[0] == pytest.approx(37.5)
    assert age_test.iloc[1] == pytest.approx(26.0)


@pytest.mark.unit
def test_impute_age_by_group_falls_back_to_global_median() -> None:
    train = pd.DataFrame(
        {"Age": [22.0, 38.0], "Title": ["Mr", "Mrs"], "Pclass": [3, 1]}
    )
    test = pd.DataFrame(
        {"Age": [np.nan], "Title": ["Rare"], "Pclass": [2]}
    )
    _age_train, age_test = impute_age_by_group(train, test)
    assert age_test.iloc[0] == pytest.approx(30.0)


@pytest.mark.unit
def test_impute_age_by_group_preserves_non_nan() -> None:
    train = pd.DataFrame(
        {"Age": [22.0, 38.0], "Title": ["Mr", "Mrs"], "Pclass": [1, 1]}
    )
    test = pd.DataFrame(
        {"Age": [99.0], "Title": ["Mr"], "Pclass": [1]}
    )
    _age_train, age_test = impute_age_by_group(train, test)
    assert age_test.iloc[0] == 99.0
