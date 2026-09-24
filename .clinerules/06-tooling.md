# Tooling

## Пакетный менеджер: uv

```bash
uv sync --extra dev   # установить все зависимости в .venv/
uv add pandas         # добавить пакет (правит pyproject.toml + uv.lock)
uv tool install kaggle  # установить CLI как глобальный инструмент
uv run pytest         # запустить команду в venv
```

`pip install` запрещён.

## Python

- Версия: **3.11** (фиксируется `.python-version`)
- Стиль: PEP 8 + line-length 100 (Ruff)
- Типизация: **mypy strict** для `src/insurance_risk/`

## Ruff (lint + format)

```bash
make lint      # ruff check
make format    # ruff format
```

Игнорируемые правила: `E501` (line too long), `PLR0913` (много аргументов),
`PLR2004` (магические числа), `TRY003`, `ANN101`, `ANN102`.

## Mypy strict

```bash
make typecheck
```

Внешние библиотеки (`lightgbm.*`, `catboost.*`, …) — `ignore_missing_imports = true`
(см. `pyproject.toml`). Свои модули — строгая типизация.

## Pytest

```bash
make test         # все тесты
make test-unit    # только unit (mark: unit)
```

Конвенции:
- Все тесты в `tests/`, имена `test_<module>.py`
- Smoke-тест с 1000 строк → быстрая проверка пайплайна без полного train
- Coverage ≥ 70% для `src/insurance_risk/` (см. pyproject.toml)

## Make как единая точка входа

- `make help` — список всех целей
- Все цели — phony (`make` всегда пересобирает)
- Идемпотентность: цели не должны падать при повторном запуске

## Kaggle CLI

```bash
# Установка (один раз)
make install-kaggle

# Аутентификация — токен хранится в ~/.kaggle/access_token (chmod 600)
# Создание:
mkdir -p ~/.kaggle && printf '%s' "$KAGGLE_API_TOKEN" > ~/.kaggle/access_token && chmod 600 ~/.kaggle/access_token

# Использование
kaggle competitions list
kaggle competitions submit -c findata-policyholders -f predictions/submission.csv -m "msg"
kaggle competitions submissions findata-policyholders
```
