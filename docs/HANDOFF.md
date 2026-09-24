# HANDOFF — kaggle-boost

> Источник истины для трансфера контекста между сессиями AI-агента.

## Текущее состояние

**Стадия**: bootstrap complete (catalog + streak + scripts).

**Готово**:
- [x] Структура проекта + Makefile + AGENTS.md + README.md + pyproject.toml
- [x] `kaggle_boost.catalog` — 61 бейдж как dataclass (8 категорий, 3 tier)
- [x] `kaggle_boost.streak` — state machine для login-streak (load/save/touch/current_streak)
- [x] `scripts/streak_login.py`, `scripts/streak_status.py`
- [x] Tests: 40/40 PASSED, ruff clean, mypy strict clean
- [x] `docs/PROFILE_PLAN.md`, `docs/ACHIEVEMENTS.md`

**Не готово (следующие шаги)**:
- [ ] `kaggle_boost.api` — REST wrapper (для `profile-audit`, `achievements-pull`)
- [ ] `kaggle_boost.publisher` — публикация ноутбуков из шаблонов
- [ ] `kaggle_boost.datasets` — публикация датасетов с README
- [ ] `kaggle_boost.submit` — обобщённый competition submit
- [ ] `scripts/profile_audit.py` — Rich-таблица состояния профиля
- [ ] `scripts/achievements_pull.py` + `achievements_diff.py`
- [ ] `scripts/notebooks_publish.py`, `datasets_publish.py`
- [ ] `scripts/competition_submit.py`
- [ ] `content/datasets/ev-adoption-train/*` — копия из `~/Repositories/evehicle_pred/data/`
- [ ] `content/notebooks/templates/eda.ipynb.j2` — Jinja2 шаблон
- [ ] GitHub repo `maxbogus/kaggle-boost` (публичный)
- [ ] Первый publish-dataset (для Dataset Creator + Documenter + Tagger + API)
- [ ] Первый publish-notebook (для Python Coder + Code Tagger + Notebook Modeler)
- [ ] Cron: `0 9 * * * cd ~/repositories/kaggle && make streak-login`

## Key Decisions

См. `docs/ledger/decisions.jsonl` (append-only).

| ID | Decision | Context |
|---|---|---|
| DEC-001 | Fork structure from `~/Repositories/insurance/` | Конвенции Makefile, .clinerules, ledger |
| DEC-002 | uv + ruff + mypy strict + pytest | Единый toolchain для всех проектов |
| DEC-003 | CLI via subprocess на старте, REST постепенно | Минимизация зависимостей, проще старт |
| DEC-004 | Catalog = pure dataclasses, без сети | Контрактная таблица, тесты без mock |
| DEC-005 | StreakState = pydantic BaseModel | Валидация ISO-дат, сериализация JSON |

## Open Questions

1. Имя GitHub-репо: `kaggle-boost` или другое? (default: `kaggle-boost`)
2. Какой первый датасет публиковать: копия `evehicle_pred` или `insurance`?
3. Какой шаблон ноутбука: EDA или baseline-tutorial?

## Контекст для следующей сессии

```bash
cd ~/repositories/kaggle
make help           # все targets
make streak-login   # идемпотентно для сегодня
make streak-status  # показывает streak и пороги
```

Базовая метрика прогресса: `make achievements-pull` (snapshot) +
`make achievements-diff` (что нового).
