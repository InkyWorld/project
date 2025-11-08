# Backend API - Task Manager

## Технологічний стек

- **Python**: 3.10+
- **FastAPI**: Сучасний веб-фреймворк для Python
- **Pydantic**: Валідація даних
- **Poetry**: Управління залежностями
- **pytest**: Тестування

## Встановлення

### 1. Встановіть Poetry

Якщо Poetry не встановлено:
```bash
# Windows (PowerShell)
(Invoke-WebRequest -Uri https://install.python-poetry.org -UseBasicParsing).Content | python -

# Linux/Mac
curl -sSL https://install.python-poetry.org | python3 -
```

### 2. Встановіть залежності

```bash
cd backend
poetry install
```

### 3. Активуйте віртуальне середовище

```bash
poetry shell
```

## Запуск сервера

```bash
poetry run uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Сервер буде доступний:
- API: http://localhost:8000
- Документація: http://localhost:8000/docs
- Альтернативна документація: http://localhost:8000/redoc

## Тестування

```bash
# Запуск всіх тестів
poetry run pytest

# Детальний вивід
poetry run pytest -v

# З покриттям коду
poetry run pytest --cov=app --cov-report=html
```

## Структура коду

- `app/main.py`: Основний файл з API endpoints та логікою
- `tests/test_api.py`: Набір тестів для перевірки функціональності

## Моделі даних

### Task
- `id`: UUID - унікальний ідентифікатор
- `title`: str - назва задачі (1-200 символів)
- `description`: str (опціонально) - опис (до 1000 символів)
- `status`: str - статус (`pending`, `in_progress`, `completed`)
- `priority`: str - пріоритет (`low`, `medium`, `high`)
- `created_at`: datetime - дата створення
- `updated_at`: datetime - дата останнього оновлення

