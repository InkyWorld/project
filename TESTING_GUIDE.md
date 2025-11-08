# Інструкція з запуску тестів

## Структура тестів

Тести розбиті по типах та файлах:

### Backend тести (`backend/tests/`)

#### Юніт-тести (Unit Tests)
- `test_models.py` - тести моделей бази даних (User, Task, Category, Tag)
- `test_repositories.py` - тести репозиторіїв (UserRepository, TaskRepository)
- `test_security.py` - тести безпеки (хешування паролів, JWT токени)

#### Інтеграційні тести (Integration Tests)
- `test_integration_api.py` - інтеграційні тести API endpoints з автентифікацією

#### Функціональні тести (Functional Tests)
- `test_functional_frontend.py` - функціональні тести, що симулюють роботу фронтенду через API

#### Навантажувальні тести (Load Tests)
- `test_load.py` - навантажувальні тести з використанням Locust

#### Тести безпеки (Security Tests)
- `test_security_penetration.py` - базові penetration тести

### Frontend тести (`frontend/tests/`)

#### UI тести (UI Tests)
- `ui_test.spec.js` - Playwright тести для UI

## Вимоги

### Backend
- Python 3.10+
- Poetry або pip
- pytest
- pytest-cov (для coverage)
- httpx (для API тестів)
- locust (для навантажувальних тестів)

### Frontend
- Node.js 16+
- npm
- Playwright

## Встановлення залежностей

### Backend

```bash
cd backend

# З Poetry
poetry install

# Або без Poetry
pip install pytest pytest-cov httpx locust
```

### Frontend

```bash
cd frontend

# Встановити залежності
npm install

# Встановити Playwright браузери
npx playwright install
```

## Запуск тестів

### Backend тести

#### Всі тести

**Linux/Mac:**
```bash
cd backend
poetry run pytest
# або
pytest
```

**Windows:**
```cmd
cd backend
poetry run pytest
# або
pytest
```

#### Конкретний файл тестів

```bash
# Юніт-тести моделей
pytest tests/test_models.py

# Тести репозиторіїв
pytest tests/test_repositories.py

# Тести безпеки
pytest tests/test_security.py

# Інтеграційні тести
pytest tests/test_integration_api.py

# Функціональні тести
pytest tests/test_functional_frontend.py
```

#### Конкретний тест

```bash
pytest tests/test_models.py::TestUserModel::test_create_user
```

#### З покриттям коду (Coverage)

```bash
pytest --cov=app --cov-report=html --cov-report=term
```

Результати покриття будуть в `htmlcov/index.html`

#### Навантажувальні тести (Locust)

```bash
# Запустити Locust веб-інтерфейс
locust -f tests/test_load.py --host=http://localhost:8000

# Або в headless режимі
locust -f tests/test_load.py --host=http://localhost:8000 --headless -u 10 -r 2 -t 30s
```

Відкрити браузер на `http://localhost:8089` для веб-інтерфейсу Locust

#### Тести безпеки

```bash
pytest tests/test_security_penetration.py -v
```

### Frontend тести

#### UI тести (Playwright)

```bash
cd frontend

# Запустити всі UI тести
npx playwright test

# Запустити в UI режимі (з вікном браузера)
npx playwright test --ui

# Запустити конкретний тест
npx playwright test ui_test.spec.js

# Запустити в debug режимі
npx playwright test --debug
```

**Примітка:** Перед запуском UI тестів потрібно запустити backend та frontend сервери.

## Скрипти для запуску

### Backend

#### Linux/Mac (`backend/tests/run_all_tests.sh`)

```bash
#!/bin/bash
cd "$(dirname "$0")/.."
poetry run pytest tests/ -v --cov=app --cov-report=term
```

#### Windows (`backend/tests/run_all_tests.bat`)

```batch
@echo off
cd /d %~dp0\..
poetry run pytest tests\ -v --cov=app --cov-report=term
pause
```

### Запуск через Python скрипт

```bash
cd backend
python run_tests.py
```

## Типи тестів детально

### 1. Юніт-тести (Unit Tests)

**Файли:**
- `test_models.py`
- `test_repositories.py`
- `test_security.py`

**Що тестується:**
- Створення та валідація моделей
- Методи репозиторіїв
- Хешування паролів
- Створення та валідація JWT токенів

**Приклад:**
```python
def test_create_user(test_db):
    user = User(username="test", email="test@example.com", ...)
    test_db.add(user)
    test_db.commit()
    assert user.id is not None
```

### 2. Інтеграційні тести (Integration Tests)

**Файл:** `test_integration_api.py`

**Що тестується:**
- API endpoints з автентифікацією
- Взаємодія між компонентами
- База даних та API разом

**Приклад:**
```python
def test_create_task_authenticated(client, registered_user_token):
    headers = {"Authorization": f"Bearer {registered_user_token}"}
    response = client.post("/api/tasks", json={...}, headers=headers)
    assert response.status_code == 201
```

### 3. Функціональні тести (Functional Tests)

**Файл:** `test_functional_frontend.py`

**Що тестується:**
- Повні сценарії використання
- Реєстрація → Вхід → Створення задачі → Редагування → Видалення
- Статистика та фільтри

### 4. Навантажувальні тести (Load Tests)

**Файл:** `test_load.py`

**Що тестується:**
- Продуктивність API під навантаженням
- Кількість запитів в секунду
- Час відповіді
- Обробка одночасних запитів

**Параметри:**
- `-u` - кількість користувачів
- `-r` - spawn rate (швидкість додавання користувачів)
- `-t` - тривалість тесту

### 5. Тести безпеки (Security Tests)

**Файл:** `test_security_penetration.py`

**Що тестується:**
- SQL injection захист
- XSS захист
- Авторизація та доступ
- Валідація вхідних даних

### 6. UI тести (UI Tests)

**Файл:** `frontend/tests/ui_test.spec.js`

**Що тестується:**
- Відображення сторінок
- Взаємодія з елементами
- Навігація
- Форми та валідація

## Налаштування тестового середовища

### Backend

Тести використовують окрему тестову базу даних (`test_tasks.db`), яка створюється автоматично та видаляється після тестів.

### Frontend

UI тести потребують запущених серверів:
1. Backend на `http://localhost:8000`
2. Frontend на `http://localhost:8080`

## CI/CD інтеграція

### GitHub Actions приклад

```yaml
name: Tests

on: [push, pull_request]

jobs:
  backend-tests:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - uses: actions/setup-python@v2
        with:
          python-version: '3.10'
      - name: Install dependencies
        run: |
          cd backend
          pip install poetry
          poetry install
      - name: Run tests
        run: |
          cd backend
          poetry run pytest tests/ -v

  frontend-tests:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - uses: actions/setup-node@v2
        with:
          node-version: '16'
      - name: Install dependencies
        run: |
          cd frontend
          npm install
          npx playwright install
      - name: Run UI tests
        run: |
          cd frontend
          npx playwright test
```

## Покриття коду (Code Coverage)

### Запуск з покриттям

```bash
cd backend
pytest --cov=app --cov-report=html --cov-report=term-missing
```

### Перегляд результатів

Відкрити `htmlcov/index.html` в браузері для детального звіту.

### Мінімальне покриття

Додати в `pytest.ini`:
```ini
[tool:pytest]
addopts = --cov=app --cov-fail-under=80
```

## Діагностика проблем

### Тести не знаходять модулі

```bash
# Додати шлях до PYTHONPATH
export PYTHONPATH="${PYTHONPATH}:$(pwd)/backend"
```

### Помилки з базою даних

Переконайтеся, що тестова БД може бути створена:
```bash
# Перевірити права доступу
ls -la backend/test_tasks.db
```

### Playwright не знаходить браузери

```bash
npx playwright install
npx playwright install-deps  # для системних залежностей
```

## Найкращі практики

1. **Ізоляція тестів:** Кожен тест має бути незалежним
2. **Очищення:** Використовуйте fixtures для setup/teardown
3. **Назви:** Використовуйте описові назви тестів
4. **AAA Pattern:** Arrange, Act, Assert
5. **Моки:** Використовуйте моки для зовнішніх залежностей

## Додаткові ресурси

- [Pytest документація](https://docs.pytest.org/)
- [Playwright документація](https://playwright.dev/)
- [Locust документація](https://docs.locust.io/)

