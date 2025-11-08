# Testing Guide

Цей документ описує всі типи тестів для проекту Task Manager.

## Структура тестів

### 1. Юніт-тести (Unit Tests)

Юніт-тести перевіряють окремі компоненти системи ізольовано.

#### Файли:
- `test_security.py` - Тести для безпеки (хешування паролів, JWT токени)
- `test_models.py` - Тести для моделей бази даних
- `test_repositories.py` - Тести для репозиторіїв

#### Запуск:
```bash
cd backend
poetry run pytest tests/test_security.py -v
poetry run pytest tests/test_models.py -v
poetry run pytest tests/test_repositories.py -v
```

### 2. Інтеграційні тести (Integration Tests)

Інтеграційні тести перевіряють взаємодію між компонентами.

#### Файли:
- `test_integration_api.py` - Тести для API endpoints
- `test_api.py` - Базові тести API

#### Запуск:
```bash
poetry run pytest tests/test_integration_api.py -v
poetry run pytest tests/test_api.py -v
```

### 3. Функціональні тести (Functional Tests)

Функціональні тести перевіряють повні workflow користувача.

#### Файли:
- `test_functional_frontend.py` - Симуляція frontend workflow через API

#### Запуск:
```bash
poetry run pytest tests/test_functional_frontend.py -v
```

### 4. UI тести (UI Tests)

UI тести перевіряють інтерфейс користувача в браузері.

#### Файли:
- `frontend/tests/ui_test.spec.js` - Playwright тести

#### Встановлення:
```bash
cd frontend
npm install -D @playwright/test
npx playwright install
```

#### Запуск:
```bash
# Запустіть backend сервер
cd backend
poetry run uvicorn app.main:app --reload

# В іншому терміналі, запустіть frontend сервер
cd frontend
python -m http.server 8080

# В третьому терміналі, запустіть тести
cd frontend
npx playwright test
```

### 5. Навантажувальні тести (Load Tests)

Навантажувальні тести перевіряють продуктивність системи під навантаженням.

#### Файли:
- `test_load.py` - Locust тести

#### Встановлення:
```bash
pip install locust
```

#### Запуск:
```bash
# Запустіть backend сервер
cd backend
poetry run uvicorn app.main:app --reload

# В іншому терміналі, запустіть Locust
cd backend
locust -f tests/test_load.py --host=http://localhost:8000

# Відкрийте браузер: http://localhost:8089
```

### 6. Тести безпеки (Security Tests)

Тести безпеки перевіряють захист від атак.

#### Файли:
- `test_security_penetration.py` - Тести безпеки та penetration testing

#### Запуск:
```bash
poetry run pytest tests/test_security_penetration.py -v
```

## Запуск всіх тестів

### Backend тести:
```bash
cd backend
poetry run pytest tests/ -v --cov=app --cov-report=html
```

### Frontend тести:
```bash
cd frontend
npx playwright test
```

## Покриття коду (Code Coverage)

Для перевірки покриття коду тестами:

```bash
cd backend
poetry run pytest tests/ --cov=app --cov-report=term-missing
```

Генерація HTML звіту:
```bash
poetry run pytest tests/ --cov=app --cov-report=html
open htmlcov/index.html
```

## Налаштування тестів

### Конфігурація pytest

Файл `pyproject.toml` містить налаштування pytest:

```toml
[tool.pytest.ini_options]
testpaths = ["tests"]
python_files = ["test_*.py"]
python_functions = ["test_*"]
```

### Тестова база даних

Тести використовують окрему тестову базу даних `test_tasks.db`, яка створюється та видаляється для кожного тесту.

## Написання нових тестів

### Структура тесту:

```python
def test_something(client, test_db):
    """Опис тесту"""
    # Arrange
    # Act
    # Assert
```

### Приклад:

```python
def test_create_task(client, test_db):
    """Test task creation"""
    # Register and login
    client.post("/api/auth/register", json={...})
    login_response = client.post("/api/auth/login", data={...})
    token = login_response.json()["access_token"]
    
    # Create task
    response = client.post(
        "/api/tasks",
        json={"title": "Test Task"},
        headers={"Authorization": f"Bearer {token}"}
    )
    
    # Assert
    assert response.status_code == 201
    assert response.json()["title"] == "Test Task"
```

## Поради

1. **Ізоляція тестів**: Кожен тест повинен бути незалежним
2. **Очищення**: Використовуйте fixtures для очищення даних
3. **Тестові дані**: Використовуйте унікальні дані (наприклад, з timestamp)
4. **Асерти**: Завжди перевіряйте статус код та дані відповіді
5. **Документація**: Додавайте docstrings до тестів

## Troubleshooting

### Проблема: Тести не знаходять модулі
**Рішення**: Переконайтеся, що ви знаходитесь в директорії `backend` і що `app` модуль доступний.

### Проблема: База даних заблокована
**Рішення**: Переконайтеся, що тестова база даних `test_tasks.db` не використовується іншим процесом.

### Проблема: Playwright не знаходить браузер
**Рішення**: Запустіть `npx playwright install` для встановлення браузерів.

## Додаткові ресурси

- [pytest документація](https://docs.pytest.org/)
- [Playwright документація](https://playwright.dev/)
- [Locust документація](https://docs.locust.io/)

