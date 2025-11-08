# Організація тестів

Тести розбиті по категоріям для кращої організації та запуску.

**Детальний опис тестів:** Див. [TEST_DESCRIPTIONS.md](./TEST_DESCRIPTIONS.md)

**Розбиття тестів по категоріях:** Див. [TEST_CATEGORIES.md](./TEST_CATEGORIES.md)

## Швидкий старт

### Покриття тестами
```bash
cd backend

# Базовий запуск (може зайняти час для всіх тестів)
poetry run pytest tests/ --cov=app --cov-report=html

# Швидший варіант - по категоріях (рекомендовано)
poetry run pytest tests/unit/ tests/integration/ tests/functional/ tests/security/ \
  --cov=app --cov-report=html --cov-append

# Або термінальний вивід (найшвидше)
poetry run pytest tests/ --cov=app --cov-report=term

# Відкрити backend/htmlcov/index.html в браузері для перегляду звіту
```

**Примітка:** Якщо тести зависають при запуску з покриттям, див. [RUN_COVERAGE.md](./RUN_COVERAGE.md) для детальних інструкцій та альтернативних підходів.

### Навантажувальні тести
```bash
# Термінал 1: Запустити сервер
cd backend && poetry run uvicorn app.main:app --reload

# Термінал 2: Запустити Locust (з UI)
cd backend && locust -f tests/load/test_load.py --host=http://localhost:8000
# Відкрити http://localhost:8089 в браузері

# Або headless режим для великого навантаження (ВАЖЛИВО: з директорії backend!):
cd backend
locust -f tests/load/test_load.py --host=http://localhost:8000 \
  --headless -u 1000 -r 100 -t 10m --html=load_test_report.html
```

### Фронтенд тести
```bash
# Термінал 1: Запустити backend
cd backend && poetry run uvicorn app.main:app --reload

# Термінал 2: Запустити frontend
cd frontend && npm start

# Термінал 3: Запустити тести (спочатку встановіть Playwright)
cd frontend && npm install -D @playwright/test && npx playwright install
npx playwright test
```

## Структура категорій

### 1. Unit Tests (Юніт-тестування)
**Директорія:** `tests/unit/`

**Файли:**
- `test_models.py` - Тести моделей SQLAlchemy (User, Task)
- `test_repositories.py` - Тести репозиторіїв (UserRepository, TaskRepository)
- `test_security.py` - Тести утиліт безпеки (password hashing, JWT tokens)

**Що тестує:**
- Окремі компоненти ізольовано
- Бізнес-логіку без залежності від API
- Утиліти та хелпери

**Запуск:**
```bash
cd backend
poetry run pytest tests/unit/ -v
```

**Приклад запуску конкретного тесту:**
```bash
poetry run pytest tests/unit/test_models.py::TestUserModel::test_create_user -v
poetry run pytest tests/unit/test_security.py::TestJWTTokens::test_token_with_custom_expiration -v
```

### 2. Integration Tests (Інтеграційне тестування)
**Директорія:** `tests/integration/`

**Файли:**
- `test_integration_api.py` - Тести API endpoints з реальною БД та автентифікацією
- `test_api.py` - Базові тести API endpoints (перевірка автентифікації)

**Що тестує:**
- Взаємодію між компонентами
- API endpoints з автентифікацією
- Роботу з базою даних
- Повний flow запит-відповідь

**Запуск:**
```bash
cd backend
poetry run pytest tests/integration/ -v
```

**Приклад запуску конкретного тесту:**
```bash
poetry run pytest tests/integration/test_integration_api.py::TestAuthAPI::test_register_user -v
```

### 3. Functional Tests (Функціональне тестування)
**Директорія:** `tests/functional/`

**Файли:**
- `test_functional_frontend.py` - Симуляція frontend workflows через API

**Що тестує:**
- Повні user workflows
- End-to-end сценарії
- Бізнес-процеси (реєстрація → логін → створення задачі → ...)

**Запуск:**
```bash
cd backend
poetry run pytest tests/functional/ -v
```

**Приклад запуску конкретного тесту:**
```bash
poetry run pytest tests/functional/test_functional_frontend.py::TestFrontendWorkflow::test_user_registration_and_login_flow -v
```

### 4. UI Tests (Тестування UI)
**Директорія:** `frontend/tests/`

**Файли:**
- `ui_test.spec.js` - Playwright тести для frontend

**Що тестує:**
- UI компоненти
- Взаємодію користувача з інтерфейсом
- Візуальні елементи та поведінку
- Drag & drop функціональність
- Форми та валідацію

**Запуск:**
```bash
cd frontend
npm test
# або
npx playwright test
```

**Приклад запуску конкретного тесту:**
```bash
npx playwright test ui_test.spec.js -g "login"
```

### 5. Load Tests (Навантажувальні тести)
**Директорія:** `tests/load/`

**Файли:**
- `test_load.py` - Locust load tests

**Що тестує:**
- Продуктивність під навантаженням
- Масштабованість
- Обробку одночасних запитів
- Час відповіді під навантаженням

**Запуск:**
```bash
# 1. Запустити сервер (в одному терміналі)
cd backend
uvicorn app.main:app --reload

# 2. В іншому терміналі запустити Locust
cd backend
locust -f tests/load/test_load.py --host=http://localhost:8000

# 3. Відкрити http://localhost:8089 в браузері
# 4. Налаштувати кількість користувачів та швидкість створення
# 5. Запустити тест та переглянути результати
```

**Запуск для дуже великого навантаження (headless режим):**
```bash
# Запуск з командного рядка без UI (для CI/CD або великих навантажень)
# ВАЖЛИВО: Команду потрібно запускати з директорії backend!
cd backend

# Базове навантаження: 100 користувачів, швидкість створення 10/сек, тривалість 5 хвилин
locust -f tests/load/test_load.py --host=http://localhost:8000 \
  --headless -u 100 -r 10 -t 5m

# Середнє навантаження: 500 користувачів, швидкість створення 50/сек, тривалість 10 хвилин
locust -f tests/load/test_load.py --host=http://localhost:8000 \
  --headless -u 500 -r 50 -t 10m

# Високе навантаження: 1000 користувачів, швидкість створення 100/сек, тривалість 15 хвилин
locust -f tests/load/test_load.py --host=http://localhost:8000 \
  --headless -u 1000 -r 100 -t 15m

# Екстремальне навантаження: 5000 користувачів, швидкість створення 200/сек, тривалість 30 хвилин
locust -f tests/load/test_load.py --host=http://localhost:8000 \
  --headless -u 5000 -r 200 -t 30m

# Збереження результатів у HTML файл
locust -f tests/load/test_load.py --host=http://localhost:8000 \
  --headless -u 1000 -r 100 -t 10m --html=load_test_report.html

# Збереження результатів у CSV
locust -f tests/load/test_load.py --host=http://localhost:8000 \
  --headless -u 1000 -r 100 -t 10m --csv=load_test_results

# Використання StressTestUser класу (коротші інтервали між запитами)
locust -f tests/load/test_load.py --host=http://localhost:8000 \
  --headless -u 2000 -r 200 -t 20m --user-class=StressTestUser
```

**Параметри командного рядка:**
- `-u, --users` - кількість одночасних користувачів
- `-r, --spawn-rate` - швидкість створення користувачів (користувачів/секунду)
- `-t, --run-time` - тривалість тесту (формат: 10s, 5m, 1h)
- `--headless` - запуск без веб-інтерфейсу
- `--html` - збереження звіту в HTML файл
- `--csv` - збереження результатів в CSV файли
- `--user-class` - вибір класу користувача (TaskManagerUser, QuickTestUser, StressTestUser)

**Рекомендації для тестування:**
1. **Почніть з малого:** Спочатку протестуйте з 10-50 користувачами
2. **Поступово збільшуйте:** Збільшуйте навантаження поступово (100 → 500 → 1000 → 5000)
3. **Моніторинг:** Спостерігайте за CPU, пам'яттю та мережею під час тестування
4. **База даних:** Переконайтеся, що БД може обробляти велику кількість запитів
5. **Таймаути:** Налаштуйте таймаути для запитів у конфігурації сервера

### 6. Security Tests (Тести безпеки)
**Директорія:** `tests/security/`

**Файли:**
- `test_security_penetration.py` - Penetration та security тести

**Що тестує:**

#### 6.1. XSS (Cross-Site Scripting) - Міжсайтове виконання скриптів
- `test_xss_protection` - Перевірка захисту від XSS атак
- Тестує, чи система правильно обробляє потенційно небезпечний HTML/JavaScript код

**Запуск:**
```bash
cd backend
poetry run pytest tests/security/test_security_penetration.py::TestSecurity::test_xss_protection -v
```

#### 6.2. SQL Injection - SQL-ін'єкції
- `test_sql_injection_protection` - Перевірка захисту від SQL ін'єкцій
- Тестує, чи параметризовані запити захищають від SQL ін'єкцій

**Запуск:**
```bash
cd backend
poetry run pytest tests/security/test_security_penetration.py::TestSecurity::test_sql_injection_protection -v
```

#### 6.3. IDOR (Insecure Direct Object Reference) - Прямі вказівники на об'єкти
- `test_idor_task_access` - Перевірка, що користувачі не можуть отримати доступ до чужих задач
- `test_idor_comment_access` - Перевірка, що користувачі не можуть отримати доступ до чужих коментарів
- `test_idor_user_info_access` - Перевірка, що користувачі не можуть отримати доступ до інформації інших користувачів

**Запуск:**
```bash
cd backend
poetry run pytest tests/security/test_security_penetration.py::TestIDOR -v
```

#### 6.4. Configuration Vulnerabilities - Вразливості конфігурацій веб-застосунків
- `test_debug_mode_disabled` - Перевірка, що debug mode вимкнено
- `test_error_messages_not_revealing` - Перевірка, що помилки не розкривають системну інформацію
- `test_cors_configuration` - Перевірка правильної конфігурації CORS
- `test_security_headers` - Перевірка наявності security headers
- `test_secret_key_not_exposed` - Перевірка, що секретні ключі не розкриваються
- `test_database_connection_string_not_exposed` - Перевірка, що рядки підключення до БД не розкриваються

**Запуск:**
```bash
cd backend
poetry run pytest tests/security/test_security_penetration.py::TestConfiguration -v
```

#### 6.5. CSRF (Cross-Site Request Forgery) - Підробка міжсайтових запитів
- `test_csrf_token_validation` - Перевірка CSRF захисту (якщо реалізовано)
- `test_csrf_same_origin_policy` - Перевірка same-origin policy

**Запуск:**
```bash
cd backend
poetry run pytest tests/security/test_security_penetration.py::TestCSRF -v
```

#### 6.6. Інші тести безпеки
- `test_unauthorized_access` - Перевірка, що неавторизовані користувачі не можуть отримати доступ
- `test_invalid_token` - Перевірка відхилення невалідних токенів
- `test_token_tampering` - Перевірка відхилення підроблених токенів
- `test_brute_force_protection` - Базова перевірка захисту від brute force атак
- `test_password_hash_not_exposed` - Перевірка, що хеші паролів не розкриваються
- `test_sensitive_data_in_logs` - Перевірка, що чутливі дані не потрапляють в логи
- `test_oversized_input` - Перевірка захисту від надмірно великих вводів
- `test_special_characters` - Перевірка обробки спеціальних символів

**Запуск всіх тестів безпеки:**
```bash
cd backend
poetry run pytest tests/security/ -v
```

## Детальний опис тестів

Для детального опису кожного тесту та за що він відповідає, див. файл [TEST_DESCRIPTIONS.md](./TEST_DESCRIPTIONS.md)

## Запуск всіх тестів

### Backend тести
```bash
cd backend

# Всі тести
poetry run pytest tests/ -v

# З покриттям (HTML звіт)
poetry run pytest tests/ --cov=app --cov-report=html

# З покриттям (термінальний вивід)
poetry run pytest tests/ --cov=app --cov-report=term

# З покриттям (XML звіт для CI/CD)
poetry run pytest tests/ --cov=app --cov-report=xml

# З покриттям (JSON звіт)
poetry run pytest tests/ --cov=app --cov-report=json

# Покриття з мінімальним порогом (fail якщо покриття < 80%)
poetry run pytest tests/ --cov=app --cov-report=html --cov-fail-under=80

# Покриття конкретного модуля
poetry run pytest tests/ --cov=app.routers --cov-report=html

# Покриття з виключенням файлів
poetry run pytest tests/ --cov=app --cov-report=html --cov-config=.coveragerc

# Тільки швидкі тести (без load)
poetry run pytest tests/ -v -m "not slow"

# Тільки unit тести
poetry run pytest tests/unit/ -v

# Тільки integration тести
poetry run pytest tests/integration/ -v

# Тільки functional тести
poetry run pytest tests/functional/ -v

# Тільки security тести
poetry run pytest tests/security/ -v
```

### Frontend тести
```bash
cd frontend

# Встановлення залежностей (якщо ще не встановлено)
npm install
npx playwright install

# Запуск тестів (Playwright автоматично запустить сервери, якщо вони не запущені)
npm test

# Або вручну (якщо потрібен запущений backend та frontend сервер):
# 1. Запустити backend: cd backend && poetry run uvicorn app.main:app --reload
# 2. Запустити frontend: cd frontend && npm start
# 3. Запустити тести:
npm test

# Інші команди:
npm run test:ui          # Інтерактивний UI режим
npm run test:debug       # Debug режим
npm run test:headed      # З відображенням браузера
npm run test:report      # Перегляд звіту

# Запуск конкретного тесту
npx playwright test ui_test.spec.js

# Запуск з фільтром
npx playwright test -g "login"

# Запуск у конкретному браузері
npx playwright test --project=chromium
npx playwright test --project=firefox
npx playwright test --project=webkit
```

## Запуск тестів по одному (рекомендовано для дебагу)

### Unit тести
```bash
cd backend

# Тест моделі User
poetry run pytest tests/unit/test_models.py::TestUserModel::test_create_user -v

# Тест JWT токенів
poetry run pytest tests/unit/test_security.py::TestJWTTokens::test_token_with_custom_expiration -v

# Тест репозиторію
poetry run pytest tests/unit/test_repositories.py::TestUserRepository::test_create_user -v
```

### Integration тести
```bash
cd backend

# Тест реєстрації
poetry run pytest tests/integration/test_integration_api.py::TestAuthAPI::test_register_user -v

# Тест логіну
poetry run pytest tests/integration/test_integration_api.py::TestAuthAPI::test_login_success -v

# Тест створення задачі
poetry run pytest tests/integration/test_integration_api.py::TestTasksAPI::test_create_task_authenticated -v
```

### Security тести
```bash
cd backend

# XSS тест
poetry run pytest tests/security/test_security_penetration.py::TestSecurity::test_xss_protection -v

# SQL Injection тест
poetry run pytest tests/security/test_security_penetration.py::TestSecurity::test_sql_injection_protection -v

# IDOR тест
poetry run pytest tests/security/test_security_penetration.py::TestIDOR::test_idor_task_access -v

# CSRF тест
poetry run pytest tests/security/test_security_penetration.py::TestCSRF::test_csrf_token_validation -v

# Configuration тест
poetry run pytest tests/security/test_security_penetration.py::TestConfiguration::test_debug_mode_disabled -v
```

## Структура файлів

```
backend/tests/
├── unit/                      # Юніт-тести
│   ├── test_models.py         # Тести моделей
│   ├── test_repositories.py  # Тести репозиторіїв
│   └── test_security.py      # Тести безпеки (JWT, password hashing)
├── integration/               # Інтеграційні тести
│   ├── test_integration_api.py  # Тести API endpoints
│   └── test_api.py            # Базові тести API
├── functional/                # Функціональні тести
│   └── test_functional_frontend.py  # End-to-end workflows
├── load/                      # Навантажувальні тести
│   └── test_load.py           # Locust load tests
├── security/                  # Тести безпеки
│   └── test_security_penetration.py  # Penetration тести
└── conftest.py                # Pytest конфігурація та fixtures

frontend/tests/
└── ui_test.spec.js            # Playwright UI тести
```

## Наявність тестів безпеки

### ✅ XSS (Cross-Site Scripting)
- **Тест:** `TestSecurity::test_xss_protection`
- **Статус:** ✅ Присутній
- **Запуск:** `poetry run pytest tests/security/test_security_penetration.py::TestSecurity::test_xss_protection -v`

### ✅ SQL Injection
- **Тест:** `TestSecurity::test_sql_injection_protection`
- **Статус:** ✅ Присутній
- **Запуск:** `poetry run pytest tests/security/test_security_penetration.py::TestSecurity::test_sql_injection_protection -v`

### ✅ IDOR (Insecure Direct Object Reference)
- **Тести:**
  - `TestIDOR::test_idor_task_access` - доступ до чужих задач
  - `TestIDOR::test_idor_comment_access` - доступ до чужих коментарів
  - `TestIDOR::test_idor_user_info_access` - доступ до інформації інших користувачів
- **Статус:** ✅ Присутні
- **Запуск:** `poetry run pytest tests/security/test_security_penetration.py::TestIDOR -v`

### ✅ Configuration Vulnerabilities
- **Тести:**
  - `TestConfiguration::test_debug_mode_disabled` - debug mode вимкнено
  - `TestConfiguration::test_error_messages_not_revealing` - помилки не розкривають інформацію
  - `TestConfiguration::test_cors_configuration` - CORS конфігурація
  - `TestConfiguration::test_security_headers` - security headers
  - `TestConfiguration::test_secret_key_not_exposed` - секретні ключі не розкриваються
  - `TestConfiguration::test_database_connection_string_not_exposed` - рядки підключення не розкриваються
- **Статус:** ✅ Присутні
- **Запуск:** `poetry run pytest tests/security/test_security_penetration.py::TestConfiguration -v`

### ✅ CSRF (Cross-Site Request Forgery)
- **Тести:**
  - `TestCSRF::test_csrf_token_validation` - валідація CSRF токенів
  - `TestCSRF::test_csrf_same_origin_policy` - same-origin policy
- **Статус:** ✅ Присутні
- **Запуск:** `poetry run pytest tests/security/test_security_penetration.py::TestCSRF -v`

## Маркери тестів

Використовуйте маркери для групування:

```python
@pytest.mark.unit
def test_something():
    pass

@pytest.mark.integration
def test_api():
    pass

@pytest.mark.slow  # для load tests
def test_load():
    pass
```

## Примітки

- Всі тести використовують окрему тестову БД (`test_tasks.db`)
- Тести автоматично очищають БД після виконання
- UI тести потребують запущеного frontend сервера
- Load тести потребують запущеного backend сервера
- Тести безпеки перевіряють реальні вразливості та захист від них

## Troubleshooting

### Проблема: "no such table: users"
**Рішення:** Переконайтеся, що всі моделі імпортовані в `conftest.py` перед `Base.metadata.create_all()`

### Проблема: PermissionError при видаленні test_tasks.db
**Рішення:** Це нормально на Windows - тести автоматично обробляють це. Файл буде видалено при наступному запуску.

### Проблема: Тести падають через автентифікацію
**Рішення:** Переконайтеся, що використовуєте `json=` замість `data=` для login endpoint
