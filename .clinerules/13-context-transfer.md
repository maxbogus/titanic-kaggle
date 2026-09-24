# Context Transfer (Handoff)

## Зачем

Каждая сессия (Cline, или другой агент) стартует с нуля. Чтобы не терять контекст:

1. Все важные факты и решения → `docs/ledger/{decisions,findings}.jsonl`
2. Текущее состояние и ближайшие шаги → `docs/HANDOFF.md`
3. Факты о данных → `docs/EDA.md`

## `docs/HANDOFF.md` — формат

```markdown
# HANDOFF — Insurance Risk Classification

> Последнее обновление: 2026-09-23 14:30

## Текущая задача
T-007: обучить baseline и три GBM, выбрать лучшую по OOF-AUC.

## Состояние
- EDA: ✅ готово (`docs/EDA.md`)
- Baseline (LogReg): ✅ OOF-AUC = 0.6812
- LightGBM v1: ✅ OOF-AUC = 0.7421
- CatBoost v1: ✅ OOF-AUC = 0.7489 (лучший)
- XGBoost v1: ✅ OOF-AUC = 0.7398
- Submission: ❌ ещё не сделан

## Ближайшие шаги
1. T-008: перегнать фичи — добавить target-encoding для brand_model
2. T-009: зафиксировать сабмит CatBoost v1 на Kaggle
3. T-010: написать короткий пост-мортем в `docs/NOTE-001.md`

## Открытые вопросы
- Имеет ли смысл пробовать стекинг LGBM + CatBoost? (см. D-004)
- Нужен ли feature selection? Top-20 importance покрывает 80% gain?

## Файлы для следующей сессии
- `src/insurance_risk/features.py` — добавить `add_target_encoding()`
- `scripts/train_lgbm.py` — увеличить n_estimators до 2000
- `docs/ledger/decisions.jsonl` — последняя запись D-007
```

## Когда обновлять

- В конце каждой сессии (если были значимые изменения)
- Перед коммитом, который меняет архитектуру
- После каждого значимого решения (RICE > 5)

## Каждый ответ заканчивается блоком

```markdown
## CONTEXT HANDOFF

**Сделал**: <список>
**Состояние**: <что готово, что нет>
**Следующий шаг**: <что делать дальше>
**Обновить**: <какие файлы перечитать в следующей сессии>
```

## Что НЕ делать

- ❌ Забыть обновить HANDOFF в конце сессии
- ❌ Хранить состояние только в голове / в чате
- ❌ Делать HANDOFF слишком длинным (>200 строк)
