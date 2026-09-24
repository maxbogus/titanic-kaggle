# AGENTS.md — kaggle-boost (Profile Booster)

> Универсальные правила для AI-агентов (Cline, Claude Code, Aider, …) на этом проекте.
> Цель — **раскрутить Kaggle-профиль**: бейджи, контент, активность, социалка.

---

## Project Overview

Локальный CLI-инструмент для систематического «прокачивания» Kaggle-профиля через:
- **Content-машина**: пайплайн публикации ноутбуков/датасетов из шаблонов.
- **Activity-машина**: трекинг бейджей, логин-страйк, регулярные сабмиты.
- **Social-машина**: комментарии, форки, голоса, Discord-интеграция.

| Атрибут | Значение |
|---|---|
| Платформа | Kaggle (REST API + Kaggle CLI) |
| Стек | Python 3.11, requests, rich, typer, jinja2, nbformat, pydantic |
| Toolchain | uv + ruff + mypy strict + pytest |
| Методология | TDD (RED → GREEN → REFACTOR), EDA-first, ledger of decisions |
| CI | make check-all (lint + typecheck + test) |
| Repo | github.com/maxbogus/kaggle-boost (target) |

## Architecture

```
content/  ->  src/kaggle_boost/  ->  scripts/  ->  ml/cache/  ->  docs/ledger/
   (notebooks,     (catalog, api,      (CLI wrappers,   (Kaggle API    (decisions,
    datasets,       streak,             Makefile          responses)     findings,
    portfolio)      publisher,          entry points)                     submissions)
                    notebooks,
                    datasets,
                    submit,
                    tracker)
```

## Directory Structure

```
kaggle/
|-- data/                        # downloaded CSVs (gitignored)
|-- src/kaggle_boost/            # Python core
|   |-- catalog.py               # AchievementCatalog
|   |-- api.py                   # Kaggle REST API wrapper
|   |-- streak.py                # login-streak state machine
|   |-- publisher.py             # publish notebooks/datasets
|   |-- notebooks.py             # .ipynb <-> dict
|   |-- datasets.py              # datasets create/update/tag
|   |-- submit.py                # competition submit (CSV)
|   |-- tracker.py               # append-only ledger
|   |-- config.py
|   |-- cli.py
|   `-- py.typed
|-- scripts/                     # CLI entry points
|-- content/                     # source content (in git)
|   |-- notebooks/templates/
|   |-- datasets/
|   `-- portfolio/
|-- ml/streak/                   # state.json (gitignored)
|-- ml/cache/                    # API cache (gitignored)
|-- predictions/                 # submission.csv (gitignored)
|-- docs/
|   |-- HANDOFF.md
|   |-- PROFILE_PLAN.md
|   |-- ACHIEVEMENTS.md
|   `-- ledger/
|-- tests/
|-- pyproject.toml
|-- Makefile
|-- README.md
|-- AGENTS.md
|-- .clinerules/                 # 7 files
`-- .gitignore
```

## Commands

| Action | Command |
|---|---|
| Install deps | make install |
| Install Kaggle CLI | make install-kaggle |
| Login streak (cron) | make streak-login |
| Streak status | make streak-status |
| Profile audit | make profile-audit |
| Achievements pull | make achievements-pull |
| Achievements diff | make achievements-diff |
| Publish notebook | make publish-notebook NOTEBOOK=<slug> |
| Publish dataset | make publish-dataset DATASET=<slug> |
| Submit to Kaggle | make submit COMP=<slug> |
| Plans for today | make plans-today |
| Lint | make lint |
| Format | make format |
| Typecheck | make typecheck |
| Test | make test |
| Full check | make check-all |

## Quick Rules

1. **Catalog-first:** AchievementCatalog is the contract; all modules reference it.
2. **Data-agnostic core:** src/kaggle_boost/ knows nothing about paths; only typed-parameter functions.
3. **CLI-as-scripts:** every action is a CLI in scripts/, invoked from Makefile. No notebooks as production.
4. **TDD (RED -> GREEN -> REFACTOR):** write tests first for every module.
5. **Network safety:** all Kaggle API calls wrapped in try/except, logged; tests use responses mock.
6. **Secrets:** token ONLY in ~/.kaggle/access_token (chmod 600). NEVER in .env or in repo.
7. **Idempotency:** streak-login and submit are idempotent within a day.
8. **Memory budget:** never load large CSVs (>1 MB) into LLM context.
9. **Conventional Commits:** feat:, fix:, docs:, chore(profile):, experiment:.
10. **Ledger:** every decision (RICE > 5) -> docs/ledger/decisions.jsonl. Every submission -> submissions.jsonl.
11. **No silent failures:** all network errors and missing resources -> explicit exit code != 0 + logger.error.
12. **GitHub linkage:** target-repo maxbogus/kaggle-boost for GitHub Coder badge.

## Key Files

- src/kaggle_boost/catalog.py - all ~80 badges as dataclasses with heuristics
- src/kaggle_boost/api.py - REST wrapper for Kaggle API
- src/kaggle_boost/streak.py - state machine for login-streak
- scripts/profile_audit.py - Rich table of current state
- docs/PROFILE_PLAN.md - 90-day roadmap
- docs/ACHIEVEMENTS.md - badge map and status

## Don't do

- NEVER commit ~/.kaggle/access_token or any credentials
- NEVER auto-submit (only via explicit make submit)
- NEVER auto-publish (only via explicit make publish-*)
- NEVER use pip install (only uv)
- NEVER read large CSVs (>1 MB) into LLM context
- NEVER ignore network errors

## Cross-References

- Structure: ~/Repositories/insurance/ (Makefile, AGENTS.md, .clinerules/, ledger)
- Submission pattern: ~/Repositories/evehicle_pred/scripts/submit.py
- Data source (first dataset): ~/Repositories/evehicle_pred/data/train.csv
- Data source (second dataset): ~/Repositories/insurance/data/insclass_train.csv

## Reuse from other projects

| Project | What we took |
|---|---|
| ~/Repositories/insurance/ | src/ structure, script entry point, Makefile with auto-help, AGENTS.md + .clinerules/, docs/ledger/{decisions,findings}.jsonl, .gitignore for artifacts, uv workspace, pytest markers |
| ~/Repositories/evehicle_pred/ | scripts/submit.py + docs/submissions_manifest.jsonl pattern, manifest logic, artifact contract |
