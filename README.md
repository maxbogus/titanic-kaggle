# Kaggle Boost: Automated Profile Growth CLI

A local, automated toolkit to systematically grow a Kaggle profile. It handles the mechanical overhead of badge tracking, login streak maintenance, notebook scaffolding, and competition submissions, allowing focus on actual data science and modeling.

## The Problem & Solution
A high-ranking Kaggle profile requires three parallel engines:
1. **Content**: High-usability public notebooks and datasets.
2. **Activity**: Daily logins, regular submissions, completed courses.
3. **Social**: Community engagement (comments, forks, votes).

`kaggle-boost` automates the repetitive tasks. It enforces engineering rigor (TDD, strict typing) on profile management, turning ad-hoc actions into a repeatable, auditable pipeline.

## Quick Start

```bash
# 1. Setup
cd ~/repositories/kaggle
make install                # uv sync
make install-kaggle         # Install Kaggle CLI
# Place your token at ~/.kaggle/access_token (chmod 600)

# 2. Daily Operations
make help                   # View full target list
make profile-audit          # Render current profile + achievement score
make streak-login           # Touch session (idempotent, cron-friendly)
make plans-today            # Get recommended actions from docs/PROFILE_PLAN.md

# 3. Competition Submission (e.g., Titanic)
make submit-dry COMP=titanic  # Validate submission.csv locally (no API call)
make submit COMP=titanic      # Upload + record in docs/ledger/submissions.jsonl
make submit-status COMP=titanic  # Fetch recent public leaderboard scores
```

## Titanic Baseline (Proof of Concept)
The repository includes a reproducible baseline for the Titanic competition:

```bash
uv run python scripts/eda_titanic.py                # Generates docs/EDA_titanic.md + figures
uv run python scripts/train_titanic_baseline.py     # Generates predictions/submission.csv
make submit COMP=titanic                            # Uploads to Kaggle
```
**Result**: Public LB score `0.76555` (Logistic Regression baseline, recorded 2026-09-24).  
**Badges earned**: Competitor, Getting Started Competitor.

## Core Commands
| Target | Function |
| :--- | :--- |
| `make profile-audit` | Pulls profile data and renders a Rich table of achievements. |
| `make achievements-diff` | Identifies new badges acquired since the last snapshot. |
| `make streak-status` | Displays current login-streak length. |
| `make publish-notebook NOTEBOOK=<slug>` | Publishes a notebook from a local template. |
| `make publish-dataset DATASET=<slug>` | Publishes a dataset with an auto-generated README. |
| `make check-all` | Runs the full quality gate: `ruff` + `mypy strict` + `pytest`. |

## Architecture
Data and control flow strictly separated:
```text
content/  →  src/kaggle_boost/  →  scripts/  →  ml/cache/  →  docs/ledger/
(notebooks,    (catalog, api,      (CLI entry    (Kaggle API    (decisions,
 datasets,     streak,             points,       responses)     findings,
 portfolio)    publisher,          Makefile                     submissions)
               submit, tracker)
```
*See `AGENTS.md` for the full system map and operational rules.*

## Achievement Catalog
The system tracks ~80 Kaggle badges via a static dataclass catalog:
```python
from kaggle_boost.catalog import CATALOG, AchievementCategory

notebook_badges = [a for a in CATALOG.values() if a.category == AchievementCategory.NOTEBOOK]
```
Each badge defines its `slug`, `category`, `requirements`, `action` (CLI or manual), and `status_heuristic` for automated detection from the public profile.

## Engineering Conventions
This repository enforces production-grade standards, even for a utility tool:
- **Conventional Commits**: `feat:`, `fix:`, `docs:`, `chore(profile):`, `experiment:`.
- **TDD**: RED → GREEN → REFACTOR cycle enforced for every new module.
- **Strict Typing**: `mypy strict` is mandatory; no implicit `Any`.
- **Security**: Secrets reside *only* in `~/.kaggle/access_token`. Never committed.
- **Memory Efficiency**: Large CSVs are never loaded into LLM context. Operations use `head -N` or optimized `pandas` chunking.

## Roadmap
See `docs/PROFILE_PLAN.md` for the detailed 90-day execution plan.

## License
MIT
