# Категорії тестів

Цей файл містить розбиття всіх тестів по категоріям для швидкого пошуку та організації.

## 🔒 Тести безпеки (Security Tests)

### XSS (Cross-Site Scripting) - Міжсайтове виконання скриптів

**Файл:** `tests/security/test_security_penetration.py`

- **`TestSecurity::test_xss_protection`**
  - **Що перевіряє:** Захист від XSS атак
  - **Опис:** Перевіряє, чи система правильно обробляє потенційно небезпечний HTML/JavaScript код у полях задач
  - **Запуск:** `poetry run pytest tests/security/test_security_penetration.py::TestSecurity::test_xss_protection -v`

### SQL Injection - SQL-ін'єкції

**Файл:** `tests/security/test_security_penetration.py`

- **`TestSecurity::test_sql_injection_protection`**
  - **Що перевіряє:** Захист від SQL ін'єкцій
  - **Опис:** Перевіряє, чи параметризовані запити захищають від SQL ін'єкцій при пошуку задач
  - **Запуск:** `poetry run pytest tests/security/test_security_penetration.py::TestSecurity::test_sql_injection_protection -v`

### IDOR (Insecure Direct Object Reference) - Прямі вказівники на об'єкти

**Файл:** `tests/security/test_security_penetration.py`

- **`TestIDOR::test_idor_task_access`**
  - **Що перевіряє:** Доступ до чужих задач
  - **Опис:** Перевіряє, що користувачі не можуть отримати доступ до задач інших користувачів (GET, PUT, DELETE)
  - **Запуск:** `poetry run pytest tests/security/test_security_penetration.py::TestIDOR::test_idor_task_access -v`

- **`TestIDOR::test_idor_comment_access`**
  - **Що перевіряє:** Доступ до чужих коментарів
  - **Опис:** Перевіряє, що користувачі не можуть отримати доступ до коментарів чужих задач
  - **Запуск:** `poetry run pytest tests/security/test_security_penetration.py::TestIDOR::test_idor_comment_access -v`

- **`TestIDOR::test_idor_user_info_access`**
  - **Що перевіряє:** Доступ до інформації інших користувачів
  - **Опис:** Перевіряє, що користувачі не можуть отримати доступ до інформації інших користувачів
  - **Запуск:** `poetry run pytest tests/security/test_security_penetration.py::TestIDOR::test_idor_user_info_access -v`

### Configuration Vulnerabilities - Вразливості конфігурацій веб-застосунків

**Файл:** `tests/security/test_security_penetration.py`

- **`TestConfiguration::test_debug_mode_disabled`**
  - **Що перевіряє:** Debug mode вимкнено
  - **Опис:** Перевіряє, що помилки не розкривають stack traces або чутливу інформацію
  - **Запуск:** `poetry run pytest tests/security/test_security_penetration.py::TestConfiguration::test_debug_mode_disabled -v`

- **`TestConfiguration::test_error_messages_not_revealing`**
  - **Що перевіряє:** Повідомлення про помилки не розкривають системну інформацію
  - **Опис:** Перевіряє, що помилки логіну не розкривають, чи існує користувач
  - **Запуск:** `poetry run pytest tests/security/test_security_penetration.py::TestConfiguration::test_error_messages_not_revealing -v`

- **`TestConfiguration::test_cors_configuration`**
  - **Що перевіряє:** Правильна конфігурація CORS
  - **Опис:** Перевіряє обробку CORS preflight запитів
  - **Запуск:** `poetry run pytest tests/security/test_security_penetration.py::TestConfiguration::test_cors_configuration -v`

- **`TestConfiguration::test_security_headers`**
  - **Що перевіряє:** Наявність security headers
  - **Опис:** Перевіряє, що сервер не розкриває версію (X-Content-Type-Options, X-Frame-Options тощо)
  - **Запуск:** `poetry run pytest tests/security/test_security_penetration.py::TestConfiguration::test_security_headers -v`

- **`TestConfiguration::test_secret_key_not_exposed`**
  - **Що перевіряє:** Секретні ключі не розкриваються
  - **Опис:** Перевіряє, що SECRET_KEY не потрапляє в API відповіді
  - **Запуск:** `poetry run pytest tests/security/test_security_penetration.py::TestConfiguration::test_secret_key_not_exposed -v`

- **`TestConfiguration::test_database_connection_string_not_exposed`**
  - **Що перевіряє:** Рядки підключення до БД не розкриваються
  - **Опис:** Перевіряє, що помилки не розкривають database connection string
  - **Запуск:** `poetry run pytest tests/security/test_security_penetration.py::TestConfiguration::test_database_connection_string_not_exposed -v`

### CSRF (Cross-Site Request Forgery) - Підробка міжсайтових запитів

**Файл:** `tests/security/test_security_penetration.py`

- **`TestCSRF::test_csrf_token_validation`**
  - **Що перевіряє:** CSRF захист (якщо реалізовано)
  - **Опис:** Перевіряє, що state-changing операції вимагають авторизації
  - **Запуск:** `poetry run pytest tests/security/test_security_penetration.py::TestCSRF::test_csrf_token_validation -v`

- **`TestCSRF::test_csrf_same_origin_policy`**
  - **Що перевіряє:** Same-origin policy
  - **Опис:** Перевіряє концепції same-origin policy
  - **Запуск:** `poetry run pytest tests/security/test_security_penetration.py::TestCSRF::test_csrf_same_origin_policy -v`

### Інші тести безпеки

**Файл:** `tests/security/test_security_penetration.py`

- **`TestSecurity::test_unauthorized_access`** - Перевіряє, що неавторизовані користувачі не можуть отримати доступ
- **`TestSecurity::test_invalid_token`** - Перевіряє відхилення невалідних та прострочених токенів
- **`TestSecurity::test_token_tampering`** - Перевіряє відхилення підроблених токенів
- **`TestSecurity::test_brute_force_protection`** - Перевіряє базовий захист від brute force атак
- **`TestSecurity::test_password_hash_not_exposed`** - Перевіряє, що хеші паролів не розкриваються
- **`TestSecurity::test_cors_headers`** - Перевіряє наявність CORS заголовків
- **`TestSecurity::test_sensitive_data_in_logs`** - Перевіряє, що чутливі дані не потрапляють в логи
- **`TestSecurity::test_rate_limiting_basic`** - Перевіряє базове rate limiting
- **`TestInputValidation::test_oversized_input`** - Перевіряє захист від надмірно великих вводів
- **`TestInputValidation::test_special_characters`** - Перевіряє обробку спеціальних символів

**Запуск всіх тестів безпеки:**
```bash
cd backend
poetry run pytest tests/security/ -v
```

## 🧪 Юніт-тестування (Unit Tests)

**Директорія:** `tests/unit/`

Юніт-тестування перевіряє найменші окремі частини коду (юніти) ізольовано.

### Моделі (Models)

**Файл:** `tests/unit/test_models.py`

#### TestUserModel
- **`test_create_user`** - Перевіряє створення користувача в БД
- **`test_user_is_admin`** - Перевіряє метод `is_admin()` для адміністратора
- **`test_user_is_manager`** - Перевіряє метод `is_manager()` для менеджера
- **`test_user_default_role`** - Перевіряє роль за замовчуванням
- **`test_user_unique_username`** - Перевіряє унікальність username

#### TestTaskModel
- **`test_create_task`** - Перевіряє створення задачі в БД
- **`test_task_default_values`** - Перевіряє значення за замовчуванням
- **`test_task_assignment`** - Перевіряє призначення задачі користувачу

**Запуск:**
```bash
cd backend
poetry run pytest tests/unit/test_models.py -v
```

### Репозиторії (Repositories)

**Файл:** `tests/unit/test_repositories.py`

#### TestUserRepository
- **`test_create_user`** - Перевіряє створення користувача через репозиторій
- **`test_get_user_by_username`** - Перевіряє пошук за username
- **`test_get_user_by_email`** - Перевіряє пошук за email
- **`test_authenticate_user`** - Перевіряє автентифікацію
- **`test_user_not_found`** - Перевіряє обробку неіснуючого користувача

#### TestTaskRepository
- **`test_create_task`** - Перевіряє створення задачі через репозиторій
- **`test_get_task_by_id`** - Перевіряє отримання задачі за ID
- **`test_get_all_tasks`** - Перевіряє отримання всіх задач
- **`test_filter_tasks_by_status`** - Перевіряє фільтрацію за статусом
- **`test_update_task`** - Перевіряє оновлення задачі
- **`test_delete_task`** - Перевіряє видалення задачі

**Запуск:**
```bash
cd backend
poetry run pytest tests/unit/test_repositories.py -v
```

### Безпека (Security)

**Файл:** `tests/unit/test_security.py`

#### TestPasswordHashing
- **`test_hash_password`** - Перевіряє хешування пароля
- **`test_verify_password_correct`** - Перевіряє валідацію правильного пароля
- **`test_verify_password_incorrect`** - Перевіряє відхилення неправильного пароля
- **`test_hash_different_passwords_different_hashes`** - Перевіряє різні хеші для різних паролів
- **`test_hash_same_password_different_salts`** - Перевіряє різні хеші через сіль
- **`test_password_max_length`** - Перевіряє максимальну довжину пароля (72 байти)
- **`test_password_over_max_length`** - Перевіряє обрізання пароля понад 72 байти

#### TestJWTTokens
- **`test_create_access_token`** - Перевіряє створення JWT токена
- **`test_decode_access_token`** - Перевіряє декодування токена
- **`test_decode_invalid_token`** - Перевіряє обробку невалідного токена
- **`test_token_expiration`** - Перевіряє закінчення терміну дії
- **`test_token_with_custom_expiration`** - Перевіряє кастомний термін дії

**Запуск:**
```bash
cd backend
poetry run pytest tests/unit/test_security.py -v
```

**Запуск всіх юніт-тестів:**
```bash
cd backend
poetry run pytest tests/unit/ -v
```

## 🔗 Інтеграційне тестування (Integration Tests)

**Директорія:** `tests/integration/`

Інтеграційне тестування перевіряє, як різні модулі програми взаємодіють між собою.

### API Endpoints з автентифікацією

**Файл:** `tests/integration/test_integration_api.py`

#### TestAuthAPI
- **`test_register_user`** - Перевіряє реєстрацію користувача через API
- **`test_register_duplicate_username`** - Перевіряє відхилення дублікату username
- **`test_login_success`** - Перевіряє успішний логін
- **`test_login_wrong_password`** - Перевіряє відхилення неправильного пароля
- **`test_login_nonexistent_user`** - Перевіряє відхилення неіснуючого користувача

#### TestTasksAPI
- **`test_create_task_authenticated`** - Перевіряє створення задачі з авторизацією
- **`test_create_task_unauthenticated`** - Перевіряє відхилення без авторизації
- **`test_get_tasks_authenticated`** - Перевіряє отримання списку задач
- **`test_update_task`** - Перевіряє оновлення задачі
- **`test_delete_task`** - Перевіряє видалення задачі

#### TestKanbanAPI
- **`test_get_kanban_board`** - Перевіряє отримання канбан дошки
- **`test_move_task_in_kanban`** - Перевіряє переміщення задачі в канбан

**Запуск:**
```bash
cd backend
poetry run pytest tests/integration/test_integration_api.py -v
```

### Базові API тести

**Файл:** `tests/integration/test_api.py`

- **`test_root_endpoint`** - Перевіряє кореневий endpoint
- **`test_health_check`** - Перевіряє health check
- **`test_create_task_requires_auth`** - Перевіряє вимогу авторизації для створення
- **`test_get_tasks_requires_auth`** - Перевіряє вимогу авторизації для отримання
- **`test_get_task_by_id_requires_auth`** - Перевіряє вимогу авторизації для отримання за ID
- **`test_get_task_not_found_requires_auth`** - Перевіряє вимогу авторизації для неіснуючої задачі
- **`test_update_task_requires_auth`** - Перевіряє вимогу авторизації для оновлення
- **`test_delete_task_requires_auth`** - Перевіряє вимогу авторизації для видалення
- **`test_delete_task_not_found_requires_auth`** - Перевіряє вимогу авторизації для видалення неіснуючої
- **`test_filter_tasks_by_status_requires_auth`** - Перевіряє вимогу авторизації для фільтрації
- **`test_get_stats_requires_auth`** - Перевіряє вимогу авторизації для статистики
- **`test_create_task_validation_requires_auth`** - Перевіряє вимогу авторизації для валідації

**Запуск:**
```bash
cd backend
poetry run pytest tests/integration/test_api.py -v
```

**Запуск всіх інтеграційних тестів:**
```bash
cd backend
poetry run pytest tests/integration/ -v
```

## 🎯 Функціональне тестування (Functional Tests)

**Директорія:** `tests/functional/`

Функціональне тестування перевіряє, чи відповідає функціональність програми зазначеним вимогам.

**Файл:** `tests/functional/test_functional_frontend.py`

#### TestFrontendWorkflow
- **`test_user_registration_and_login_flow`**
  - **Що перевіряє:** Повний workflow реєстрації та логіну
  - **Опис:** Реєстрація → Логін → Доступ до захищених endpoints

- **`test_task_creation_and_management_flow`**
  - **Що перевіряє:** Повний workflow управління задачами
  - **Опис:** Створення → Оновлення → Видалення задачі

- **`test_kanban_workflow`**
  - **Що перевіряє:** Повний workflow роботи з канбан дошкою
  - **Опис:** Створення задач → Переміщення між колонками → Оновлення дошки

- **`test_filtering_and_search_workflow`**
  - **Що перевіряє:** Фільтрація та пошук задач
  - **Опис:** Фільтрація за статусом → Сортування → Пошук за назвою

- **`test_statistics_workflow`**
  - **Що перевіряє:** Отримання статистики
  - **Опис:** Перевірка статистики по задачах користувача

**Запуск:**
```bash
cd backend
poetry run pytest tests/functional/ -v
```

## 🖥️ Тестування UI (UI Tests)

**Директорія:** `frontend/tests/`

Тестування UI перевіряє, чи виглядає та працює графічний інтерфейс програми коректно.

**Файл:** `frontend/tests/ui_test.spec.js`

- **Playwright UI тести** - Перевіряє UI компоненти, взаємодію користувача з інтерфейсом, візуальні елементи та поведінку

**Запуск:**
```bash
cd frontend
npm test
# або
npx playwright test
```

## ⚡ Навантажувальне тестування (Load Tests)

**Директорія:** `tests/load/`

Навантажувальне тестування перевіряє, як система працює під очікуваним або високим навантаженням.

**Файл:** `tests/load/test_load.py`

- **Locust load tests** - Перевіряє продуктивність API під навантаженням (кількість одночасних користувачів, час відповіді)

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

## 📊 Підсумок по категоріям

| Категорія | Кількість тестів | Файли |
|-----------|------------------|-------|
| **Юніт-тестування** | 31 | `tests/unit/test_models.py`, `tests/unit/test_repositories.py`, `tests/unit/test_security.py` |
| **Інтеграційне тестування** | 24 | `tests/integration/test_integration_api.py`, `tests/integration/test_api.py` |
| **Функціональне тестування** | 5 | `tests/functional/test_functional_frontend.py` |
| **Тести безпеки** | 23 | `tests/security/test_security_penetration.py` |
| **Навантажувальні тести** | Locust | `tests/load/test_load.py` |
| **UI тести** | Playwright | `frontend/tests/ui_test.spec.js` |
| **ВСЬОГО** | **83+** | - |

## 🚀 Швидкий запуск всіх тестів

```bash
cd backend

# Всі тести
poetry run pytest tests/ -v

# Тільки юніт-тести
poetry run pytest tests/unit/ -v

# Тільки інтеграційні тести
poetry run pytest tests/integration/ -v

# Тільки функціональні тести
poetry run pytest tests/functional/ -v

# Тільки тести безпеки
poetry run pytest tests/security/ -v

# З покриттям коду
poetry run pytest tests/ --cov=app --cov-report=html
```

## 📚 Додаткова документація

- **Детальний опис тестів:** [TEST_DESCRIPTIONS.md](./TEST_DESCRIPTIONS.md)
- **Організація та запуск:** [TEST_ORGANIZATION.md](./TEST_ORGANIZATION.md)

