"""Tests for kaggle_boost.catalog — the AchievementCatalog contract."""

from __future__ import annotations

import pytest

from kaggle_boost.catalog import (
    CATALOG,
    Achievement,
    AchievementCategory,
    AchievementTier,
    automatable,
    by_category,
)

# --- Structural invariants ------------------------------------------------


def test_catalog_is_non_empty_dict() -> None:
    assert isinstance(CATALOG, dict)
    assert len(CATALOG) >= 50, "Expected at least 50 badges catalogued"


def test_catalog_keys_match_slugs() -> None:
    """Key == slug (so CATALOG[slug] works as advertised)."""
    for slug, ach in CATALOG.items():
        assert slug == ach.slug, f"Key '{slug}' != slug '{ach.slug}'"


def test_slugs_are_unique() -> None:
    seen: set[str] = set()
    for ach in CATALOG.values():
        assert ach.slug not in seen, f"Duplicate slug: {ach.slug}"
        seen.add(ach.slug)


def test_all_slugs_use_kebab_case() -> None:
    """Slug convention: lowercase + dashes only."""
    for ach in CATALOG.values():
        assert ach.slug == ach.slug.lower(), f"Slug not lowercase: {ach.slug}"
        assert " " not in ach.slug, f"Slug has space: {ach.slug}"
        assert "__" not in ach.slug, f"Slug has double underscore: {ach.slug}"


def test_categories_representative_coverage() -> None:
    """Catalog must cover all 8 categories."""
    expected_categories = set(AchievementCategory)
    actual = {ach.category for ach in CATALOG.values()}
    missing = expected_categories - actual
    assert not missing, f"Missing categories: {missing}"


def test_tier_distribution_present() -> None:
    """At least one of each tier."""
    actual = {ach.tier for ach in CATALOG.values()}
    assert AchievementTier.COMMON in actual
    assert AchievementTier.RARE in actual
    assert AchievementTier.VERY_RARE in actual


# --- Dataclass invariants -------------------------------------------------


def test_achievement_is_frozen() -> None:
    ach = CATALOG["playground-competitor"]
    with pytest.raises((AttributeError, TypeError)):
        ach.slug = "hacked"  # type: ignore[misc]


def test_achievement_is_slots() -> None:
    ach = CATALOG["playground-competitor"]
    # __slots__ classes reject arbitrary attributes
    with pytest.raises(AttributeError):
        ach.not_a_field = "x"  # type: ignore[attr-defined]


# --- by_category ----------------------------------------------------------


def test_by_category_returns_only_matching() -> None:
    notebooks = by_category(AchievementCategory.NOTEBOOK)
    assert notebooks, "Should have at least one notebook badge"
    assert all(a.category == AchievementCategory.NOTEBOOK for a in notebooks)


def test_by_category_is_sorted() -> None:
    notebooks = by_category(AchievementCategory.NOTEBOOK)
    order = {
        AchievementTier.COMMON: 0,
        AchievementTier.RARE: 1,
        AchievementTier.VERY_RARE: 2,
    }
    keys = [(order[a.tier], a.slug) for a in notebooks]
    assert keys == sorted(keys)


# --- automatable ----------------------------------------------------------


def test_automatable_excludes_manual() -> None:
    auto = automatable()
    assert auto, "Should have at least one automatable badge"
    assert all(a.action != "manual" for a in auto)


def test_automatable_actions_look_like_make_calls() -> None:
    """Every automatable action should start with 'make ' or be a CLI fragment."""
    for ach in automatable():
        assert ach.action.startswith("make ") or "kaggle " in ach.action, (
            f"Action doesn't look automatable: {ach.action!r} for {ach.slug}"
        )


# --- Spot checks: well-known badges ---------------------------------------


@pytest.mark.parametrize(
    "slug",
    [
        "playground-competitor",
        "python-coder",
        "dataset-creator",
        "7-day-login-streak",
        "vampire",
        "stylish",
        "100-day-login-streak",
    ],
)
def test_well_known_badges_present(slug: str) -> None:
    assert slug in CATALOG, f"{slug!r} missing from catalog"
    ach = CATALOG[slug]
    assert isinstance(ach, Achievement)
    assert ach.title
    assert ach.requirements


def test_playground_competitor_targets_evehicle_pred() -> None:
    """Project convention: Playground Competitor action points at s6e9."""
    ach = CATALOG["playground-competitor"]
    assert "playground-series-s6e9" in ach.action


def test_streak_login_actions_mention_streak_login() -> None:
    """All login-streak badges share the same action."""
    for slug in (
        "7-day-login-streak",
        "30-day-login-streak",
        "100-day-login-streak",
        "year-long-login-streak",
    ):
        ach = CATALOG[slug]
        assert "streak-login" in ach.action, f"{slug} action: {ach.action}"


def test_competition_family_has_all_types() -> None:
    expected = {
        "competitor",
        "getting-started-competitor",
        "research-competitor",
        "simulation-competitor",
        "santa-competitor",
        "march-mania-competitor",
        "community-competitor",
        "playground-competitor",
        "code-submitter",
    }
    assert expected.issubset(set(CATALOG.keys()))


def test_dataset_family_present() -> None:
    expected = {
        "dataset-creator",
        "api-dataset-creator",
        "linked-dataset-creator",
        "dataset-pipeline-creator",
        "dataset-documenter",
        "dataset-tagger",
    }
    assert expected.issubset(set(CATALOG.keys()))


def test_model_family_present() -> None:
    expected = {
        "model-creator",
        "model-variation-creator",
        "model-pipeline-creator",
        "linked-model-creator",
        "api-model-creator",
        "model-documenter",
        "model-tagger",
    }
    assert expected.issubset(set(CATALOG.keys()))
