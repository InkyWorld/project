# Запуск тестів з покриттям коду

## Проблема: Тести зависають при запуску з покриттям

Якщо тести зависають при запуску `poetry run pytest tests/ --cov=app --cov-report=html`, це може бути через:

1. **Велика кількість тестів** - покриття обчислюється для всіх тестів одночасно
2. **Повільне збирання даних покриття** - pytest-cov намагається відстежити всі файли
3. **Проблеми з базою даних** - тести можуть чекати на звільнення ресурсів

## Рішення

### 1. Запуск тестів по категоріях

```bash
# Тільки unit тести (швидко)
poetry run pytest tests/unit/ --cov=app --cov-report=html

# Тільки integration тести
poetry run pytest tests/integration/ --cov=app --cov-report=html

# Тільки functional тести
poetry run pytest tests/functional/ --cov=app --cov-report=html

# Тільки security тести
poetry run pytest tests/security/ --cov=app --cov-report=html
```

### 2. Запуск з обмеженням покриття

```bash
# Покриття тільки для конкретного модуля
poetry run pytest tests/ --cov=app.routers --cov-report=html

# Покриття без HTML звіту (швидше)
poetry run pytest tests/ --cov=app --cov-report=term

# Покриття з мінімальним виводом
poetry run pytest tests/ --cov=app --cov-report=term-missing -q
```

### 3. Запуск з таймаутом (якщо встановлено pytest-timeout)

```bash
# Встановлення
poetry add --group dev pytest-timeout

# Запуск з таймаутом 5 хвилин на тест
poetry run pytest tests/ --cov=app --cov-report=html --timeout=300
```

### 4. Паралельний запуск (якщо встановлено pytest-xdist)

```bash
# Встановлення
poetry add --group dev pytest-xdist

# Запуск на 4 процесах
poetry run pytest tests/ --cov=app --cov-report=html -n 4

# Автоматичне визначення кількості процесів
poetry run pytest tests/ --cov=app --cov-report=html -n auto
```

### 5. Поступовий запуск

```bash
# Спочатку без покриття - перевірити що всі тести проходять
poetry run pytest tests/ -v

# Потім з покриттям по категоріях
poetry run pytest tests/unit/ --cov=app --cov-report=html
poetry run pytest tests/integration/ --cov=app --cov-report=html --cov-append
poetry run pytest tests/functional/ --cov=app --cov-report=html --cov-append
poetry run pytest tests/security/ --cov=app --cov-report=html --cov-append

# Фінальний звіт
poetry run coverage html
```

### 6. Використання конфігурації покриття

Файл `.coveragerc` вже створено і налаштовано для оптимізації:

```bash
# Запуск з використанням конфігурації
poetry run pytest tests/ --cov=app --cov-config=.coveragerc --cov-report=html
```

## Рекомендований підхід

1. **Спочатку запустіть тести без покриття:**
   ```bash
   poetry run pytest tests/ -v
   ```

2. **Якщо всі тести проходять, запустіть покриття по категоріях:**
   ```bash
   poetry run pytest tests/unit/ tests/integration/ tests/functional/ tests/security/ \
     --cov=app --cov-report=html --cov-append
   ```

3. **Або використовуйте термінальний вивід (швидше):**
   ```bash
   poetry run pytest tests/ --cov=app --cov-report=term
   ```

4. **Для детального HTML звіту запускайте окремо:**
   ```bash
   poetry run pytest tests/unit/ --cov=app --cov-report=html
   # Відкрити htmlcov/index.html
   ```

## Діагностика

Якщо тести все ще зависають:

1. **Перевірте, який тест зависає:**
   ```bash
   poetry run pytest tests/ --cov=app --cov-report=term -v -s
   ```

2. **Запустіть тести по одному:**
   ```bash
   poetry run pytest tests/functional/test_functional_frontend.py::TestFrontendWorkflow::test_user_registration_and_login_flow \
     --cov=app --cov-report=term -v
   ```

3. **Перевірте логи:**
   ```bash
   poetry run pytest tests/ --cov=app --cov-report=term -v --log-cli-level=DEBUG
   ```

4. **Перевірте використання пам'яті:**
   - Відкрийте Task Manager (Windows) або htop (Linux)
   - Спостерігайте за використанням пам'яті під час запуску тестів

## Альтернатива: coverage без pytest

```bash
# Запуск тестів без покриття
poetry run pytest tests/ -v

# Потім запуск coverage окремо
poetry run coverage run -m pytest tests/
poetry run coverage html
poetry run coverage report
```

