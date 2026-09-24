# Cline Rules — главная точка входа

> Этот файл — единственная точка входа для Cline на проекте `insurance/`.
> Все остальные правила — модули, подключаются по контексту.

## Главный источник истины

Перед началом работы прочитай:

1. [`../AGENTS.md`](../AGENTS.md) — карта проекта, стек, структура.
2. [`../README.md`](../README.md) — quick start, команды.
3. [`06-tooling.md`](06-tooling.md) — что используем (uv, ruff, mypy, pytest).
4. [`10-ml-as-scripts.md`](10-ml-as-scripts.md) — обучение только скриптами.

## Жёсткие правила (нарушать нельзя)

1. **Не читай `data/insclass_train.csv` целиком** (>28 MB). Используй:
   - `head -N` для быстрого взгляда
   - `pandas` через `scripts/eda.py` для анализа
   - `docs/EDA.md` как источник фактов о данных

2. **Kaggle-токен** только в `~/.kaggle/access_token` (chmod 600).
   Никогда не пиши токен в код, .env в репо, или в комментарий.

3. **TDD**: красный тест → зелёный → рефактор.
   Не пиши реализацию до падающего теста.

4. **Артефакты ML**: модель = `ml/artifacts/<model>_<ts>/model.joblib`,
   метрики = `ml/artifacts/<model>_<ts>/metrics.json`.
   Не перезаписывай артефакты — каждый прогон создаёт новую папку.

5. **Handoff**: каждый значимый ответ заканчивается блоком `## CONTEXT HANDOFF`.

## Подключаемые модули

| Файл | Когда читать |
|---|---|
| [01-philosophy.md](01-philosophy.md) | Общая философия проекта (опционально) |
| [02-architecture.md](02-architecture.md) | Когда меняешь структуру |
| [06-tooling.md](06-tooling.md) | Когда добавляешь зависимость или меняешь формат |
| [08-contracts-and-artifacts.md](08-contracts-and-artifacts.md) | Когда меняешь формат артефакта модели |
| [10-ml-as-scripts.md](10-ml-as-scripts.md) | Когда пишешь обучение/инференс |
| [13-context-transfer.md](13-context-transfer.md) | В конце сессии — обнови HANDOFF.md |
| [14-decisions-ledger.md](14-decisions-ledger.md) | Когда принимаешь решение (RICE > 5) |
| [16-tdd-cycle.md](16-tdd-cycle.md) | Когда пишешь новый код |

## Чего НЕ делать (см. также `../AGENTS.md` → Don't do)

- ❌ Обучать модели в Jupyter как продакшен
- ❌ Коммитить `.venv`, `ml/artifacts/*`, `predictions/*`, `*.joblib`
- ❌ Менять random_state без записи в `docs/ledger/decisions.jsonl`
- ❌ Пропускать quality gates (`make check-all`) перед коммитом
- ❌ Использовать `pip install` — только `uv sync`
