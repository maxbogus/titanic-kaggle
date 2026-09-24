"""Achievement catalog: static dataclass table of all ~80 Kaggle badges.

Catalog is the contract. All other modules (api.py, streak.py, publisher.py,
cli.py) reference CATALOG to decide what to do next.

Schema per badge:
    slug:             canonical Kaggle name
    category:         COMPETITION | NOTEBOOK | DATASET | MODEL | LEARN | STREAK | SOCIAL | OTHER
    tier:             COMMON | RARE | VERY_RARE (rarity hint)
    requirements:     human-readable condition (English)
    action:           CLI command (or "manual")
    detectable:       True if Kaggle's public achievements endpoint reports it
    notes:            free-form hints / link to docs
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum


class AchievementCategory(StrEnum):
    """Top-level grouping for Kaggle badges."""

    COMPETITION = "competition"
    NOTEBOOK = "notebook"
    DATASET = "dataset"
    MODEL = "model"
    LEARN = "learn"
    STREAK = "streak"
    SOCIAL = "social"
    OTHER = "other"


class AchievementTier(StrEnum):
    """Rarity hint. Rarest badges are hardest to earn."""

    COMMON = "common"
    RARE = "rare"
    VERY_RARE = "very_rare"


@dataclass(frozen=True, slots=True)
class Achievement:
    """A single Kaggle badge."""

    slug: str
    title: str
    category: AchievementCategory
    tier: AchievementTier
    requirements: str
    action: str  # CLI target or "manual"
    detectable: bool = True
    notes: str = ""


# === Competitions =========================================================

_A = Achievement(
    slug="competitor",
    title="Competitor",
    category=AchievementCategory.COMPETITION,
    tier=AchievementTier.COMMON,
    requirements="Made a submission to a competition eligible for points/medals.",
    action="make submit COMP=<featured-slug>",
)
_B = Achievement(
    slug="getting-started-competitor",
    title="Getting Started Competitor",
    category=AchievementCategory.COMPETITION,
    tier=AchievementTier.COMMON,
    requirements="Made a submission to a Getting Started competition.",
    action="make submit COMP=<getting-started-slug>",
)
_C = Achievement(
    slug="research-competitor",
    title="Research Competitor",
    category=AchievementCategory.COMPETITION,
    tier=AchievementTier.RARE,
    requirements="Made a submission to a Research competition.",
    action="make submit COMP=<research-slug>",
)
_D = Achievement(
    slug="simulation-competitor",
    title="Simulation Competitor",
    category=AchievementCategory.COMPETITION,
    tier=AchievementTier.RARE,
    requirements="Made a submission to a Simulation competition.",
    action="make submit COMP=<simulation-slug>",
    notes="Typically requires an RL agent via kaggle-environments.",
)
_E = Achievement(
    slug="santa-competitor",
    title="Santa Competitor",
    category=AchievementCategory.COMPETITION,
    tier=AchievementTier.RARE,
    requirements="Made a submission to a Santa competition (annual, December).",
    action="make submit COMP=<santa-slug>",
    notes="Active only during the December season.",
)
_F = Achievement(
    slug="march-mania-competitor",
    title="March Mania Competitor",
    category=AchievementCategory.COMPETITION,
    tier=AchievementTier.RARE,
    requirements="Made a submission to a March Mania competition.",
    action="make submit COMP=<march-mania-slug>",
    notes="Active roughly January-March.",
)
_G = Achievement(
    slug="community-competitor",
    title="Community Competitor",
    category=AchievementCategory.COMPETITION,
    tier=AchievementTier.COMMON,
    requirements="Made a submission to a Community competition.",
    action="make submit COMP=<community-slug>",
)
_H = Achievement(
    slug="playground-competitor",
    title="Playground Competitor",
    category=AchievementCategory.COMPETITION,
    tier=AchievementTier.COMMON,
    requirements="Made a submission to a Playground competition.",
    action="make submit COMP=playground-series-s6e9",
)
_I = Achievement(
    slug="code-submitter",
    title="Code Submitter",
    category=AchievementCategory.COMPETITION,
    tier=AchievementTier.RARE,
    requirements="Made a submission to a code competition (bundle of code).",
    action="make submit COMP=<code-slug>",
    notes="Requires kaggle_code_submission/ package, not just CSV.",
)
_J = Achievement(
    slug="competition-modeler",
    title="Competition Modeler",
    category=AchievementCategory.NOTEBOOK,
    tier=AchievementTier.COMMON,
    requirements="Used a pretrained model in a competition notebook.",
    action="make publish-notebook NOTEBOOK=<modeling-slug>",
)


# === Streaks ==============================================================

_K = Achievement(
    slug="1-year-on-kaggle",
    title="1 Year on Kaggle",
    category=AchievementCategory.STREAK,
    tier=AchievementTier.COMMON,
    requirements="Active on Kaggle for more than 1 year.",
    action="manual",
)
_L = Achievement(
    slug="2-years-on-kaggle",
    title="2 Years on Kaggle",
    category=AchievementCategory.STREAK,
    tier=AchievementTier.COMMON,
    requirements="Active on Kaggle for more than 2 years.",
    action="manual",
)
_M = Achievement(
    slug="5-years-on-kaggle",
    title="5 Years on Kaggle",
    category=AchievementCategory.STREAK,
    tier=AchievementTier.RARE,
    requirements="Active on Kaggle for more than 5 years.",
    action="manual",
)
_N = Achievement(
    slug="10-years-on-kaggle",
    title="10 Years on Kaggle",
    category=AchievementCategory.STREAK,
    tier=AchievementTier.VERY_RARE,
    requirements="Active on Kaggle for more than 10 years.",
    action="manual",
)
_O = Achievement(
    slug="15-years-on-kaggle",
    title="15 Years on Kaggle",
    category=AchievementCategory.STREAK,
    tier=AchievementTier.VERY_RARE,
    requirements="Active on Kaggle for more than 15 years.",
    action="manual",
)
_P = Achievement(
    slug="submission-streak",
    title="Submission Streak",
    category=AchievementCategory.STREAK,
    tier=AchievementTier.COMMON,
    requirements="Submitted to a competition for 7 days in a row.",
    action="make plans-today",
)
_Q = Achievement(
    slug="super-submission-streak",
    title="Super Submission Streak",
    category=AchievementCategory.STREAK,
    tier=AchievementTier.RARE,
    requirements="Submitted to a competition for 30 days in a row.",
    action="make plans-today",
)
_R = Achievement(
    slug="mega-submission-streak",
    title="Mega Submission Streak",
    category=AchievementCategory.STREAK,
    tier=AchievementTier.VERY_RARE,
    requirements="Submitted to a competition for 100 days in a row.",
    action="make plans-today",
)
_S = Achievement(
    slug="7-day-login-streak",
    title="7 Day Login Streak",
    category=AchievementCategory.STREAK,
    tier=AchievementTier.COMMON,
    requirements="Logged in to Kaggle 7 days in a row.",
    action="make streak-login",
)
_T = Achievement(
    slug="30-day-login-streak",
    title="30 Day Login Streak",
    category=AchievementCategory.STREAK,
    tier=AchievementTier.RARE,
    requirements="Logged in to Kaggle 30 days in a row.",
    action="make streak-login",
)
_U = Achievement(
    slug="100-day-login-streak",
    title="100 Day Login Streak",
    category=AchievementCategory.STREAK,
    tier=AchievementTier.VERY_RARE,
    requirements="Logged in to Kaggle 100 days in a row.",
    action="make streak-login",
)
_V = Achievement(
    slug="year-long-login-streak",
    title="Year Long Login Streak",
    category=AchievementCategory.STREAK,
    tier=AchievementTier.VERY_RARE,
    requirements="Logged in to Kaggle 365 days in a row.",
    action="make streak-login",
)


# === Notebooks ============================================================

_W = Achievement(
    slug="python-coder",
    title="Python Coder",
    category=AchievementCategory.NOTEBOOK,
    tier=AchievementTier.COMMON,
    requirements="Created a python notebook.",
    action="make publish-notebook NOTEBOOK=python-hello",
)
_X = Achievement(
    slug="r-coder",
    title="R Coder",
    category=AchievementCategory.NOTEBOOK,
    tier=AchievementTier.COMMON,
    requirements="Created an R notebook.",
    action="make publish-notebook NOTEBOOK=r-hello",
)
_Y = Achievement(
    slug="r-markdown-coder",
    title="R Markdown Coder",
    category=AchievementCategory.NOTEBOOK,
    tier=AchievementTier.COMMON,
    requirements="Created an R Markdown script.",
    action="make publish-notebook NOTEBOOK=r-markdown-hello",
)
_Z = Achievement(
    slug="code-uploader",
    title="Code Uploader",
    category=AchievementCategory.NOTEBOOK,
    tier=AchievementTier.COMMON,
    requirements="Uploaded a notebook via the import feature.",
    action="make publish-notebook NOTEBOOK=<slug>",
    notes="Use 'kaggle kernels push' from CLI.",
)
_AA = Achievement(
    slug="api-notebook-creator",
    title="API Notebook Creator",
    category=AchievementCategory.NOTEBOOK,
    tier=AchievementTier.COMMON,
    requirements="Imported a notebook using the Kaggle API.",
    action="make publish-notebook NOTEBOOK=<slug>",
)
_AB = Achievement(
    slug="github-coder",
    title="Github Coder",
    category=AchievementCategory.NOTEBOOK,
    tier=AchievementTier.COMMON,
    requirements="Imported a notebook from Github or linked to Github.",
    action="manual",
    notes="Link the kaggle-boost repo on github.com/maxbogus once public.",
)
_AC = Achievement(
    slug="colab-coder",
    title="Colab Coder",
    category=AchievementCategory.NOTEBOOK,
    tier=AchievementTier.COMMON,
    requirements="Imported a notebook from Colab.",
    action="manual",
)
_AD = Achievement(
    slug="code-tagger",
    title="Code Tagger",
    category=AchievementCategory.NOTEBOOK,
    tier=AchievementTier.COMMON,
    requirements="Added tags to a notebook.",
    action="make publish-notebook NOTEBOOK=<slug>",
)
_AE = Achievement(
    slug="code-forker",
    title="Code Forker",
    category=AchievementCategory.NOTEBOOK,
    tier=AchievementTier.COMMON,
    requirements="Copied a notebook and made changes to it.",
    action="manual",
)
_AF = Achievement(
    slug="notebook-modeler",
    title="Notebook Modeler",
    category=AchievementCategory.NOTEBOOK,
    tier=AchievementTier.COMMON,
    requirements="Used a model in a notebook (Kaggle Model Hub).",
    action="make publish-notebook NOTEBOOK=<modeling-slug>",
)
_AG = Achievement(
    slug="utility-scripter",
    title="Utility Scripter",
    category=AchievementCategory.NOTEBOOK,
    tier=AchievementTier.COMMON,
    requirements="Created a utility script.",
    action="make publish-notebook NOTEBOOK=<utility-slug>",
)


# === Datasets =============================================================

_AH = Achievement(
    slug="dataset-creator",
    title="Dataset Creator",
    category=AchievementCategory.DATASET,
    tier=AchievementTier.COMMON,
    requirements="Created a dataset on Kaggle.",
    action="make publish-dataset DATASET=<slug>",
)
_AI = Achievement(
    slug="api-dataset-creator",
    title="API Dataset Creator",
    category=AchievementCategory.DATASET,
    tier=AchievementTier.COMMON,
    requirements="Created a dataset using the Kaggle API.",
    action="make publish-dataset DATASET=<slug>",
    notes="Use kaggle datasets create (CLI subprocess).",
)
_AJ = Achievement(
    slug="linked-dataset-creator",
    title="Linked Dataset Creator",
    category=AchievementCategory.DATASET,
    tier=AchievementTier.COMMON,
    requirements="Created a dataset from a link to a remote URL/Github/GCS.",
    action="make publish-dataset DATASET=<linked-slug>",
)
_AK = Achievement(
    slug="dataset-pipeline-creator",
    title="Dataset Pipeline Creator",
    category=AchievementCategory.DATASET,
    tier=AchievementTier.COMMON,
    requirements="Created a dataset from notebook output.",
    action="make publish-dataset DATASET=<pipeline-slug>",
)
_AL = Achievement(
    slug="dataset-documenter",
    title="Dataset Documenter",
    category=AchievementCategory.DATASET,
    tier=AchievementTier.RARE,
    requirements="Created a dataset with usability rating of 10.",
    action="make publish-dataset DATASET=<documented-slug>",
    notes="Fill all metadata fields, README with schema, examples, license.",
)
_AM = Achievement(
    slug="dataset-tagger",
    title="Dataset Tagger",
    category=AchievementCategory.DATASET,
    tier=AchievementTier.COMMON,
    requirements="Added tags to a dataset.",
    action="make publish-dataset DATASET=<slug>",
)


# === Models ===============================================================

_AN = Achievement(
    slug="model-creator",
    title="Model Creator",
    category=AchievementCategory.MODEL,
    tier=AchievementTier.COMMON,
    requirements="Created a model on Kaggle Models.",
    action="manual",
)
_AO = Achievement(
    slug="model-variation-creator",
    title="Model Variation Creator",
    category=AchievementCategory.MODEL,
    tier=AchievementTier.RARE,
    requirements="Created a model with multiple variations.",
    action="manual",
)
_AP = Achievement(
    slug="model-pipeline-creator",
    title="Model Pipeline Creator",
    category=AchievementCategory.MODEL,
    tier=AchievementTier.RARE,
    requirements="Created a model from notebook output.",
    action="manual",
)
_AQ = Achievement(
    slug="linked-model-creator",
    title="Linked Model Creator",
    category=AchievementCategory.MODEL,
    tier=AchievementTier.COMMON,
    requirements="Created a model from a remote URL.",
    action="manual",
)
_AR = Achievement(
    slug="api-model-creator",
    title="API Model Creator",
    category=AchievementCategory.MODEL,
    tier=AchievementTier.COMMON,
    requirements="Created a model via the Kaggle API.",
    action="manual",
)
_AS = Achievement(
    slug="model-documenter",
    title="Model Documenter",
    category=AchievementCategory.MODEL,
    tier=AchievementTier.VERY_RARE,
    requirements="Created a model with usability rating of 10.",
    action="manual",
)
_AT = Achievement(
    slug="model-tagger",
    title="Model Tagger",
    category=AchievementCategory.MODEL,
    tier=AchievementTier.COMMON,
    requirements="Added tags to a model.",
    action="manual",
)


# === Learn ================================================================

_AU = Achievement(
    slug="learner",
    title="Learner",
    category=AchievementCategory.LEARN,
    tier=AchievementTier.COMMON,
    requirements="Completed 1 Kaggle Learn Course.",
    action="make courses-track",
)
_AV = Achievement(
    slug="student",
    title="Student",
    category=AchievementCategory.LEARN,
    tier=AchievementTier.RARE,
    requirements="Completed 5 Kaggle Learn Courses.",
    action="make courses-track",
)
_AW = Achievement(
    slug="graduate",
    title="Graduate",
    category=AchievementCategory.LEARN,
    tier=AchievementTier.VERY_RARE,
    requirements="Completed 10 Kaggle Learn Courses.",
    action="make courses-track",
)
_AX = Achievement(
    slug="gen-ai-intensive",
    title="Completed 5-Day Gen AI Intensive",
    category=AchievementCategory.LEARN,
    tier=AchievementTier.RARE,
    requirements="Completed the 5-Day Gen AI Intensive course.",
    action="manual",
    notes="Seasonal; offered 2024 and 2025.",
)
_AY = Achievement(
    slug="ai-agents-intensive",
    title="5-Day AI Agents Intensive Course with Google",
    category=AchievementCategory.LEARN,
    tier=AchievementTier.RARE,
    requirements="Completed 5-Day AI Agents Intensive Course 2025.",
    action="manual",
)
_AZ = Achievement(
    slug="ai-agents-vibe-coding",
    title="5-Day AI Agents: Intensive Vibe Coding Course",
    category=AchievementCategory.LEARN,
    tier=AchievementTier.RARE,
    requirements="Completed 5-Day AI Agents: Intensive Vibe Coding Course 2026.",
    action="manual",
)


# === Social ===============================================================

_BA = Achievement(
    slug="kaggle-community-member",
    title="Kaggle Community Member",
    category=AchievementCategory.SOCIAL,
    tier=AchievementTier.COMMON,
    requirements="Created a Kaggle account.",
    action="manual",
    notes="Auto-issued upon signup. Already earned.",
)
_BB = Achievement(
    slug="bookmarker",
    title="Bookmarker",
    category=AchievementCategory.SOCIAL,
    tier=AchievementTier.COMMON,
    requirements="Bookmarked something on Kaggle.",
    action="manual",
)
_BC = Achievement(
    slug="vampire",
    title="Vampire",
    category=AchievementCategory.SOCIAL,
    tier=AchievementTier.COMMON,
    requirements="Turned on the Kaggle dark theme.",
    action="manual",
    notes="Settings -> Theme -> Dark.",
)
_BD = Achievement(
    slug="stylish",
    title="Stylish",
    category=AchievementCategory.SOCIAL,
    tier=AchievementTier.COMMON,
    requirements="Filled out profile (picture, tagline, bio, pinned item).",
    action="manual",
)
_BE = Achievement(
    slug="collector",
    title="Collector",
    category=AchievementCategory.SOCIAL,
    tier=AchievementTier.COMMON,
    requirements="Created a Collection in Your Work.",
    action="manual",
)
_BF = Achievement(
    slug="agent-of-discord",
    title="Agent of Discord",
    category=AchievementCategory.SOCIAL,
    tier=AchievementTier.COMMON,
    requirements="Joined Kaggle Discord and linked account.",
    action="manual",
)


# === Other ================================================================

_BG = Achievement(
    slug="benchmark-task-local-builder",
    title="Benchmark Task local builder",
    category=AchievementCategory.OTHER,
    tier=AchievementTier.VERY_RARE,
    requirements="Built and pushed a Kaggle Benchmarks task via Kaggle CLI.",
    action="manual",
)
_BH = Achievement(
    slug="stack-overflow-road-safety",
    title="Stack Overflow Road Safety Challenge Badge",
    category=AchievementCategory.OTHER,
    tier=AchievementTier.VERY_RARE,
    requirements="Entered PS-S5E10 + the Stack Overflow Challenge.",
    action="manual",
)
_BI = Achievement(
    slug="founding-benchmark-task-author",
    title="Founding Benchmark Task Author",
    category=AchievementCategory.OTHER,
    tier=AchievementTier.VERY_RARE,
    requirements="Contributed a Kaggle Benchmark task as early-access member.",
    action="manual",
    notes="By Kaggle invitation only.",
)


# === Catalog ==============================================================

CATALOG: dict[str, Achievement] = {
    a.slug: a
    for a in (
        # competitions
        _A,
        _B,
        _C,
        _D,
        _E,
        _F,
        _G,
        _H,
        _I,
        _J,
        # streaks
        _K,
        _L,
        _M,
        _N,
        _O,
        _P,
        _Q,
        _R,
        _S,
        _T,
        _U,
        _V,
        # notebooks
        _W,
        _X,
        _Y,
        _Z,
        _AA,
        _AB,
        _AC,
        _AD,
        _AE,
        _AF,
        _AG,
        # datasets
        _AH,
        _AI,
        _AJ,
        _AK,
        _AL,
        _AM,
        # models
        _AN,
        _AO,
        _AP,
        _AQ,
        _AR,
        _AS,
        _AT,
        # learn
        _AU,
        _AV,
        _AW,
        _AX,
        _AY,
        _AZ,
        # social
        _BA,
        _BB,
        _BC,
        _BD,
        _BE,
        _BF,
        # other
        _BG,
        _BH,
        _BI,
    )
}


def by_category(category: AchievementCategory) -> list[Achievement]:
    """Return all achievements in a category, sorted by tier then slug."""
    order = {
        AchievementTier.COMMON: 0,
        AchievementTier.RARE: 1,
        AchievementTier.VERY_RARE: 2,
    }
    return sorted(
        (a for a in CATALOG.values() if a.category == category),
        key=lambda a: (order[a.tier], a.slug),
    )


def automatable() -> list[Achievement]:
    """Return badges whose `action` field points at a CLI target (not 'manual')."""
    return [a for a in CATALOG.values() if a.action != "manual"]


__all__ = [
    "CATALOG",
    "Achievement",
    "AchievementCategory",
    "AchievementTier",
    "automatable",
    "by_category",
]
