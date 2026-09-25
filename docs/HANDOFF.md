# HANDOFF — kaggle-boost

> Источник истины для трансфера контекста между сессиями AI-агента.

## Текущее состояние

**Стадия**: bootstrap → Titanic submissions (v1 + v2) complete.

**Готово**:
- [x] Структура проекта + Makefile + AGENTS.md + README.md + pyproject.toml
- [x] `kaggle_boost.catalog` — 61 бейдж как dataclass (8 категорий, 3 tier)
- [x] `kaggle_boost.streak` — state machine для login-streak
- [x] `kaggle_boost.submit` — credentials, slug resolve, validation, ledger, CLI wrapper
- [x] `kaggle_boost.tuning` — pure helpers: `extract_ticket_prefix`, `find_best_threshold`, `apply_threshold`
- [x] `kaggle_boost.features_titanic` — Title, FamilySize, IsAlone, Cabin_deck, FarePerPerson, **TicketPrefix**
- [x] `scripts/streak_login.py`, `scripts/streak_status.py`
- [x] `scripts/competition_submit.py` (submit + dry-run + status)
- [x] `scripts/eda_titanic.py` → `docs/EDA_titanic.md` + 6 PNG в `docs/reports/figures/`
- [x] `scripts/train_titanic_baseline.py` → predictions/submission.csv (LogReg, CV acc=0.7935)
- [x] `scripts/train_titanic_ensembled.py` → ensemble_v1 (LR+RF+GB, CV acc=0.844)
- [x] `scripts/train_titanic_v2.py` → ensemble_v2 (threshold+ticket+multi-seed, OOF 0.8462)
- [x] Tests: **101/101 PASSED**, ruff clean, mypy strict clean
- [x] **Titanic v1 public LB = 0.77033** ✅ (from ensemble_v1)
- [x] **Titanic v2 submitted** → public LB score pending (next: `make submit-status COMP=titanic`)
- [x] Username `8311Maxim Boguslavskiy`, "Welcome to the leaderboard!" + "New personal best" подтверждено
- [x] `docs/PROFILE_PLAN.md`, `docs/ACHIEVEMENTS.md`, `docs/EDA_titanic.md`
- [x] `docs/ledger/{decisions,findings,submissions}.jsonl`

**Получено бейджей**:
- ✅ `Competitor` (first Titanic submission)
- ✅ `Getting Started Competitor` (Titanic = GS)

**Titanic v1 vs v2** (см. F-002, F-003, F-004, DEC-009, DEC-010):
- v1 (ensemble, threshold=0.5): CV 0.844 → public LB **0.77033** ✅ (ACTIVE)
- v2 (threshold-tuned + TicketPrefix + 5-seed avg): CV OOF 0.8462, best_t=0.55 → public LB **0.76794** ❌ REGRESSION
- Diff vs v1: 11/418 (2.6%) flipped predictions, all near the decision boundary
- **Active model reverted to v1** per DEC-010. Lesson: single-OOF threshold tuning on 891 rows overfits to fold-specific noise; nested CV or no-threshold-tuning is preferred for small datasets.

**Не готово (следующие шаги)**:
- [ ] Опубликовать Kaggle Notebook (Titanic EDA + baseline) → **Python Coder** + **Code Tagger**
- [ ] `content/datasets/insurance-risk-train/` с детальным README → **Dataset Creator + Documenter + Tagger**
- [ ] `kaggle_boost.api` — REST wrapper (для `profile-audit`, `achievements-pull`)
- [ ] `kaggle_boost.publisher` — публикация ноутбуков из шаблонов
- [ ] `kaggle_boost.datasets` — публикация датасетов с README
- [ ] `scripts/profile_audit.py` — Rich-таблица состояния профиля
- [ ] `scripts/achievements_pull.py` + `achievements_diff.py`
- [x] ✅ GitHub repo `maxbogus/titanic-kaggle` (публичный, remote `origin` настроен, `main` синхронизирован) → **GitHub Coder**
- [ ] Cron: `0 9 * * * cd ~/repositories/kaggle && make streak-login` → **7/30/100-Day Login Streak**
- [ ] Learn Courses (3+ курса) → **Learner / Student**

## Key Decisions

См. `docs/ledger/decisions.jsonl` (append-only).

| ID | Decision | Context |
|---|---|---|
| DEC-001 | Fork structure from `~/Repositories/insurance/` | Конвенции Makefile, .clinerules, ledger |
| DEC-002 | uv + ruff + mypy strict + pytest | Единый toolchain для всех проектов |
| DEC-003 | CLI via subprocess на старте, REST постепенно | Минимизация зависимостей |
| DEC-004 | Catalog = pure dataclasses, без сети | Контрактная таблица, тесты без mock |
| DEC-005 | StreakState = pydantic BaseModel | Валидация ISO-дат, сериализация JSON |
| DEC-006 | Refused prompt-injection в streak.py heredoc | Безопасность |
| **DEC-007** | **Titanic как первое соревнование** | **Самый дешёвый путь к Competitor + GS Competitor** |
| **DEC-008** | **TDD + портирование submit-паттерна из evehicle_pred** | **Не копировать pipeline — портировать contract/wrapper** |
| **DEC-009** | **Titanic v2: threshold tuning + ticket prefix + multi-seed** | **Закрытие 7pp gap между CV и public LB** |
| **DEC-010** | **Revert active to v1; v2 regressed (LB 0.76794 < 0.77033)** | **Single-OOF threshold tuning overfits on 891 rows; use nested CV next time** |

## Open Questions

1. ~~Имя GitHub-репо: `kaggle-boost` или другое?~~ Решено: `maxbogus/titanic-kaggle`.
2. Публиковать ли Kaggle Notebook из `docs/EDA_titanic.md` или собирать .ipynb отдельно?
3. Какой второй датасет публиковать: `insurance-risk-train` или `evehicle-adoption-train`?
4. Имеет ли смысл Titanic v3 (стэкинг, GBM семейства)? После публикации v2.
5. Делать ли публичный Kaggle Dataset с Titanic-выживаемостью по Wikipedia (только безопасные поля)?

## Контекст для следующей сессии

```bash
cd ~/repositories/kaggle
make help                          # все targets
make streak-login                  # идемпотентно для сегодня
make submit-status COMP=titanic    # узнать public LB v2
make plans-today                   # следующие действия
```

Метрика прогресса: `docs/ledger/submissions.jsonl` (append-only),
`docs/ACHIEVEMENTS.md` (таблица бейджей).

