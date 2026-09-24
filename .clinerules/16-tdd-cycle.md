# TDD Cycle

## Цикл: RED → GREEN → REFACTOR

### 1. RED — написать падающий тест

```python
# tests/test_features.py
def test_build_features_adds_brand_frequency_column():
    df = tiny_df()  # минимальный фикстуры
    out = build_features(df, freq_maps={})
    assert "brand_freq" in out.columns
    assert out["brand_freq"].iloc[0] == 1  # единственный бренд в фикстуре
```

Запустить: `uv run pytest tests/test_features.py::test_build_features_adds_brand_frequency_column`
→ **ожидаем** падение (функция/колонка не существует).

### 2. GREEN — минимальная реализация

```python
# src/insurance_risk/features.py
def build_features(df: pd.DataFrame, freq_maps: dict[str, pd.Series]) -> pd.DataFrame:
    out = df.copy()
    for col, freq in freq_maps.items():
        out[f"{col}_freq"] = df[col].map(freq).fillna(0)
    return out
```

Запустить: тот же тест → **должен** пройти.

### 3. REFACTOR — улучшить без поломки тестов

- Добавить типизацию
- Извлечь helper
- Улучшить имена

Запустить: `make check-all` — всё зелёное.

## Smoke-тест

В `tests/test_smoke.py` — быстрая проверка всего пайплайна на 1000 случайных строк:

```python
@pytest.mark.unit
def test_pipeline_smoke():
    df = pd.read_csv("data/insclass_train.csv").sample(1000, random_state=0)
    X = build_features(df.drop(columns=["target"]))
    y = df["target"]
    model = LGBMClassifier(n_estimators=10)
    model.fit(X, y)
    p = model.predict_proba(X)[:, 1]
    assert roc_auc_score(y, p) > 0.5  # лучше случайного
```

Не должен падать и не должен занимать >10 сек.

## Что НЕ делать

- ❌ Писать реализацию до падающего теста
- ❌ Менять тест, чтобы он проходил (тест = спецификация)
- ❌ Smoke-тест на полном train (100k+ строк) — будет медленным
- ❌ Тесты с реальным kaggle API (мокай)
- ❌ Skip'ать тесты без `reason="..."` в `@pytest.mark.skip`
