# Як запускати тести

## Швидкий старт

### Всі тести
```bash
cd backend
poetry run pytest tests/ -v
```

### По категоріях

#### Unit Tests (Юніт-тестування)
```bash
poetry run pytest tests/unit/ -v
```

#### Integration Tests (Інтеграційне тестування)
```bash
poetry run pytest tests/integration/ -v
```

#### Functional Tests (Функціональне тестування)
```bash
poetry run pytest tests/functional/ -v
```

#### Security Tests (Тести безпеки)
```bash
poetry run pytest tests/security/ -v
```

#### Load Tests (Навантажувальні тести)
```bash
# 1. Запустити сервер
uvicorn app.main:app --reload

# 2. В іншому терміналі
locust -f tests/load/test_load.py --host=http://localhost:8000

# 3. Відкрити http://localhost:8089
```

#### UI Tests (Тестування UI)
```bash
cd frontend
npm test
# або
npx playwright test
```

## З покриттям коду

```bash
poetry run pytest tests/ --cov=app --cov-report=html
```

## Конкретний тест

```bash
poetry run pytest tests/unit/test_security.py::TestJWTTokens::test_token_with_custom_expiration -v
```

## Структура

```
backend/tests/
├── unit/              # Юніт-тести
│   ├── test_models.py
│   ├── test_repositories.py
│   └── test_security.py
├── integration/       # Інтеграційні тести
│   └── test_integration_api.py
├── functional/        # Функціональні тести
│   └── test_functional_frontend.py
├── load/             # Навантажувальні тести
│   └── test_load.py
├── security/         # Тести безпеки
│   └── test_security_penetration.py
└── conftest.py       # Pytest конфігурація

frontend/tests/
└── ui_test.spec.js   # UI тести (Playwright)
```

