# kaggle-boost

> Local CLI toolkit to grow a Kaggle profile — badges, content, activity, streaks.

[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org)
[![uv](https://img.shields.io/badge/managed%20by-uv-blueviolet.svg)](https://github.com/astral-sh/uv)
[![Code style: ruff](https://img.shields.io/badge/code%20style-ruff-000000.svg)](https://github.com/astral-sh/ruff)
[![Type checked: mypy strict](https://img.shields.io/badge/type%20checked-mypy%20strict-blue.svg)](http://mypy-lang.org/)

## Why

A Kaggle profile that ranks well is built from three machines running in parallel:

1. **Content** — many public notebooks and datasets with high usability.
2. **Activity** — daily login, regular submissions, completed courses.
3. **Social** — Discord, comments, forks, votes.

`kaggle-boost` automates the boring parts: tracking badges, touching sessions for the login streak, scaffolding notebooks from templates, and pushing content to Kaggle.

## Quick start

```bash
# 1. Setup
cd ~/repositories/kaggle
make install                # uv sync
make install-kaggle         # installs Kaggle CLI
# Place your token at ~/.kaggle/access_token (chmod 600)

# 2. Run
make help                   # full target list
make profile-audit          # current profile + score
make streak-login           # touch session (cron-friendly)
make plans-today            # recommended actions

# 3. Submit a prediction to a competition (e.g. Titanic)
make submit-dry COMP=titanic  # validate submission.csv first (no Kaggle call)
make submit COMP=titanic      # upload + record in docs/ledger/submissions.jsonl
make submit-status COMP=titanic  # show recent public LB scores
```

### Titanic (Getting Started)

The repo ships a local baseline for the Titanic competition:

```bash
uv run python scripts/eda_titanic.py         # → docs/EDA_titanic.md + figures
uv run python scripts/train_titanic_baseline.py  # → predictions/submission.csv
make submit COMP=titanic                     # upload to Kaggle
```

Public LB for the local LogReg baseline: **0.76555** (recorded 2026-09-24, 2026-09-24T19:07Z).
Username: `8311Maxim Boguslavskiy`. Kaggle response: *"Welcome to the leaderboard! Your submission scored 0.76555."*

Бейджи получены на этом submit:
- `Competitor`
- `Getting Started Competitor`


## Targets

| Target | What it does |
|---|---|
| `make profile-audit` | Pull profile + render Rich table of achievements |
| `make achievements-pull` | Snapshot current achievements |
| `make achievements-diff` | What's new since last snapshot |
| `make streak-login` | Touch Kaggle session (idempotent for today) |
| `make streak-status` | Show current login-streak length |
| `make publish-notebook NOTEBOOK=<slug>` | Publish notebook from template |
| `make publish-dataset DATASET=<slug>` | Publish dataset with README |
| `make submit COMP=<slug>` | Submit `predictions/submission.csv` to a competition |
| `make plans-today` | Recommended actions from `docs/PROFILE_PLAN.md` |
| `make check-all` | lint + typecheck + test |

## Architecture

```
content/  →  src/kaggle_boost/  →  scripts/  →  ml/cache/  →  docs/ledger/
   (notebooks,     (catalog, api,      (CLI entry        (Kaggle API    (decisions,
    datasets,       streak,             points,           responses)     findings,
    portfolio)      publisher,          Makefile                          submissions)
                    submit,
                    tracker)
```

See [`AGENTS.md`](AGENTS.md) for the full map and the 10 Quick Rules.

## Achievements catalog

We track all ~80 Kaggle badges as a static dataclass catalog:

```python
from kaggle_boost.catalog import CATALOG, AchievementCategory

notebook_badges = [a for a in CATALOG.values() if a.category == AchievementCategory.NOTEBOOK]
```

Each badge declares:
- `slug` — canonical Kaggle name
- `category` — competition / notebook / dataset / model / learn / streak / social
- `requirements` — human-readable condition
- `action` — CLI command (or `manual`) to satisfy
- `status_heuristic` — how to detect achievement from public profile

## Roadmap

See [`docs/PROFILE_PLAN.md`](docs/PROFILE_PLAN.md) for the 90-day plan.

## Conventions

- Conventional commits: `feat:`, `fix:`, `docs:`, `chore(profile):`, `experiment:`
- TDD: RED → GREEN → REFACTOR for every module
- Secrets: only at `~/.kaggle/access_token`
- Memory: never load large CSVs into LLM context — use `head -N` or pandas scripts

## License

MIT
