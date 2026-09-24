# Contracts & Artifacts

## Файлы-контракты

Каждый артефакт модели имеет JSON-манифест:

### `ml/artifacts/<model>_<ts>/metrics.json`

```json
{
  "model": "lgbm",
  "oof_auc": 0.7421,
  "fold_aucs": [0.7405, 0.7398, 0.7431, 0.7445, 0.7427],
  "n_folds": 5,
  "n_train": 151406,
  "n_features": 87,
  "fit_time_sec": 42.3,
  "random_state": 42,
  "timestamp": "2026-09-23T14:30:22",
  "pyproject_versions": {"lightgbm": "4.3.0", "pandas": "2.2.0"}
}
```

### `ml/artifacts/<model>_<ts>/features.json`

```json
{
  "feature_names": ["variable_1", "variable_2", ...],
  "n_features": 87,
  "categorical": ["variable_5", "variable_21", "variable_22", "variable_24", "variable_28"],
  "derived": ["brand_freq", "model_freq", "brand_model_freq", "power_bin", ...],
  "dropped": ["variable_27_too_sparse"],
  "version": "v1"
}
```

### `ml/artifacts/<model>_<ts>/config.json`

```json
{
  "model_type": "lgbm",
  "hyperparams": {"n_estimators": 1000, "learning_rate": 0.05, "max_depth": -1, ...},
  "cv": {"n_splits": 5, "shuffle": true, "random_state": 42}
}
```

## Что проверяет `predict.py`

1. `metrics.json` существует и парсится
2. `model.joblib` загружается (`joblib.load`)
3. `features.json` соответствует тому, что видит модель (`model.n_features_`)
4. Test CSV имеет все ожидаемые колонки

## Leaderboard

`docs/reports/leaderboard.md` генерируется `scripts/validate.py`:

| Model | OOF-AUC | Fit time | Notes |
|---|---|---|---|
| baseline_logreg | 0.6812 | 5.2s | baseline (frequency + standard scaling) |
| lgbm_v1 | 0.7421 | 42.3s | default hyperparams, 87 features |
| catboost_v1 | 0.7489 | 67.1s | native cat handling |
| xgboost_v1 | 0.7398 | 38.4s |  |

## Что НЕ делать

- ❌ Менять формат контракта без ADR в `docs/ledger/decisions.jsonl`
- ❌ Писать метрики в `.txt` или stdout (только JSON)
- ❌ Складывать `metrics.json` в корень артефакта без префикса модели
- ❌ Забыть указать `random_state` → нельзя воспроизвести
