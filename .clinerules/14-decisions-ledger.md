# Decisions & Findings Ledger

## Где

- Решения: `docs/ledger/decisions.jsonl`
- Находки: `docs/ledger/findings.jsonl`

Append-only: никогда не редактируем старые записи, только добавляем новые.

## Формат `decisions.jsonl`

```json
{
  "id": "D-001",
  "ts": "2026-09-23T14:30:00",
  "title": "Use LightGBM as primary GBM model",
  "context": "Three GBMs available (LGBM/CatBoost/XGB). LGBM has best AUC/fit-time ratio on initial CV.",
  "decision": "Use LGBM as primary; CatBoost as secondary (native cat features).",
  "alternatives": ["CatBoost only", "XGBoost only", "Stacking"],
  "consequences": "Need to maintain both LGBM and CatBoost training scripts.",
  "tickets": ["T-001"],
  "tags": ["model-selection", "gbm"]
}
```

## Формат `findings.jsonl`

```json
{
  "id": "F-001",
  "ts": "2026-09-23T14:35:00",
  "title": "variable_6 (мощность) имеет 15% NaN — клиенты не заполнили",
  "context": "EDA показало 15234 пропусков в variable_6, все в non-target=0 группе.",
  "evidence": "docs/EDA.md → Распределение NaN по колонкам, таблица 1",
  "tickets": ["T-002"],
  "tags": ["eda", "missing-data"]
}
```

## Когда добавлять

- **Решение**: любое изменение архитектуры, выбор модели, изменение формата артефакта,
  изменение random_state, отказ от подхода. RICE > 5.
- **Находка**: неочевидный факт о данных, странное поведение метрики, новый feature
  importance insight, неожиданный failure mode.

## Как добавлять

Через heredoc (без shell-эскейпа):

```bash
cat >> docs/ledger/decisions.jsonl <<'EOF'
{"id":"D-001","ts":"2026-09-23T14:30:00", ...}
EOF
```

Или через helper-скрипт `scripts/ledger_add.py` (если есть).

## Что НЕ делать

- ❌ Удалять или редактировать старые записи
- ❌ Записывать в корень `docs/` вместо `docs/ledger/`
- ❌ Забывать `id` (монотонная нумерация: D-001, D-002, …)
- ❌ Длинный `context` (>500 слов) — лучше вынести в `docs/notes/NNN-slug.md`
