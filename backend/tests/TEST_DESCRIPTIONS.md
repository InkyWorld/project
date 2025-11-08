# Опис тестів

Цей файл містить опис всіх тестів у проекті та за що кожен тест відповідає.

## Unit Tests (Юніт-тестування)

### `tests/unit/test_models.py`

#### TestUserModel
- **`test_create_user`** - Перевіряє створення користувача в базі даних, валідацію полів (id, username, email, role, is_active, created_at)
- **`test_user_is_admin`** - Перевіряє метод `is_admin()` та `is_manager()` для користувача з роллю "admin"
- **`test_user_is_manager`** - Перевіряє метод `is_manager()` та `is_admin()` для користувача з роллю "manager"
- **`test_user_default_role`** - Перевіряє, що за замовчуванням користувач має роль "user" та не є адміністратором/менеджером
- **`test_user_unique_username`** - Перевіряє унікальність username (не можна створити двох користувачів з однаковим username)

#### TestTaskModel
- **`test_create_task`** - Перевіряє створення задачі в базі даних, валідацію полів (id, title, priority, status, user_id, created_at, position)
- **`test_task_default_values`** - Перевіряє значення за замовчуванням для задачі (status="pending", priority="medium", position=0)
- **`test_task_assignment`** - Перевіряє призначення задачі іншому користувачу (assigned_to_id)

### `tests/unit/test_repositories.py`

#### TestUserRepository
- **`test_create_user`** - Перевіряє створення користувача через репозиторій, хешування пароля, встановлення ролі за замовчуванням
- **`test_get_user_by_username`** - Перевіряє пошук користувача за username через репозиторій
- **`test_get_user_by_email`** - Перевіряє пошук користувача за email через репозиторій
- **`test_authenticate_user`** - Перевіряє автентифікацію користувача (правильний та неправильний пароль)
- **`test_user_not_found`** - Перевіряє обробку випадку, коли користувач не знайдений

#### TestTaskRepository
- **`test_create_task`** - Перевіряє створення задачі через репозиторій
- **`test_get_task_by_id`** - Перевіряє отримання задачі за ID через репозиторій
- **`test_get_all_tasks`** - Перевіряє отримання всіх задач користувача через репозиторій
- **`test_filter_tasks_by_status`** - Перевіряє фільтрацію задач за статусом (pending, completed)
- **`test_update_task`** - Перевіряє оновлення задачі через репозиторій (title, status)
- **`test_delete_task`** - Перевіряє видалення задачі через репозиторій

### `tests/unit/test_security.py`

#### TestPasswordHashing
- **`test_hash_password`** - Перевіряє хешування пароля (формат bcrypt, довжина)
- **`test_verify_password_correct`** - Перевіряє валідацію правильного пароля
- **`test_verify_password_incorrect`** - Перевіряє відхилення неправильного пароля
- **`test_hash_different_passwords_different_hashes`** - Перевіряє, що різні паролі дають різні хеші
- **`test_hash_same_password_different_salts`** - Перевіряє, що один пароль дає різні хеші через випадкову сіль, але обидва валідуються
- **`test_password_max_length`** - Перевіряє хешування пароля максимальної довжини (72 байти)
- **`test_password_over_max_length`** - Перевіряє обрізання пароля понад 72 байти

#### TestJWTTokens
- **`test_create_access_token`** - Перевіряє створення JWT токена (формат, структура)
- **`test_decode_access_token`** - Перевіряє декодування JWT токена та валідацію даних
- **`test_decode_invalid_token`** - Перевіряє обробку невалідного токена
- **`test_token_expiration`** - Перевіряє закінчення терміну дії токена
- **`test_token_with_custom_expiration`** - Перевіряє створення токена з кастомним терміном дії

### `tests/unit/test_security_extended.py`

#### TestSecurityExtended
- **`test_verify_password_non_string`** - Перевіряє обробку не-рядкових паролів при валідації
- **`test_get_password_hash_non_string`** - Перевіряє обробку не-рядкових паролів при хешуванні
- **`test_verify_password_empty_string`** - Перевіряє валідацію порожнього пароля
- **`test_get_password_hash_empty_string`** - Перевіряє хешування порожнього пароля
- **`test_decode_access_token_expired`** - Перевіряє декодування простроченого токена
- **`test_create_access_token_no_expires_delta`** - Перевіряє створення токена без кастомного терміну дії
- **`test_create_access_token_with_expires_delta`** - Перевіряє створення токена з кастомним терміном дії
- **`test_password_hash_fallback`** - Перевіряє механізм fallback при хешуванні пароля
- **`test_verify_password_fallback`** - Перевіряє механізм fallback при валідації пароля

### `tests/unit/test_permissions.py`

#### TestPermissions
- **`test_require_admin_with_admin`** - Перевіряє require_admin з адміністратором (не повинно викликати помилку)
- **`test_require_admin_with_user`** - Перевіряє require_admin з звичайним користувачем (повинно викликати HTTPException 403)
- **`test_require_manager_with_manager`** - Перевіряє require_manager з менеджером (не повинно викликати помилку)
- **`test_require_manager_with_admin`** - Перевіряє require_manager з адміністратором (адмін повинен проходити перевірку менеджера)
- **`test_require_manager_with_user`** - Перевіряє require_manager з звичайним користувачем (повинно викликати HTTPException 403)
- **`test_can_manage_task_as_admin`** - Перевіряє can_manage_task з адміністратором (повинен мати доступ до будь-якої задачі)
- **`test_can_manage_task_as_manager`** - Перевіряє can_manage_task з менеджером (повинен мати доступ до будь-якої задачі)
- **`test_can_manage_task_as_owner`** - Перевіряє can_manage_task коли користувач є власником задачі
- **`test_can_manage_task_as_assigned`** - Перевіряє can_manage_task коли користувач призначений на задачу
- **`test_can_manage_task_as_assigned_none`** - Перевіряє can_manage_task коли assigned_to_id є None
- **`test_can_manage_task_unauthorized`** - Перевіряє can_manage_task коли користувач не має відношення до задачі

### `tests/unit/test_database.py`

#### TestDatabase
- **`test_get_db`** - Перевіряє dependency get_db для отримання DB сесії
- **`test_get_db_closes_on_exception`** - Перевіряє, що get_db закриває базу даних при винятку
- **`test_init_db_creates_tables`** - Перевіряє, що init_db створює всі необхідні таблиці
- **`test_database_connection`** - Перевіряє підключення до бази даних
- **`test_database_engine_config`** - Перевіряє конфігурацію database engine
- **`test_session_local_config`** - Перевіряє конфігурацію SessionLocal

### `tests/unit/test_repositories_extended.py`

#### TestCategoryRepository
- **`test_get_all_categories`** - Перевіряє отримання всіх категорій користувача
- **`test_get_category_by_id`** - Перевіряє отримання категорії за ID
- **`test_get_category_by_id_wrong_user`** - Перевіряє, що користувач не може отримати чужу категорію
- **`test_create_category`** - Перевіряє створення категорії
- **`test_create_category_default_color`** - Перевіряє створення категорії з коліром за замовчуванням
- **`test_delete_category`** - Перевіряє видалення категорії

#### TestTagRepository
- **`test_get_all_tags`** - Перевіряє отримання всіх тегів користувача
- **`test_get_tag_by_id`** - Перевіряє отримання тега за ID
- **`test_get_tag_by_id_wrong_user`** - Перевіряє, що користувач не може отримати чужий тег
- **`test_get_or_create_new_tag`** - Перевіряє get_or_create з новим тегом (створює)
- **`test_get_or_create_existing_tag`** - Перевіряє get_or_create з існуючим тегом (повертає існуючий)
- **`test_delete_tag`** - Перевіряє видалення тега

#### TestCommentRepository
- **`test_get_comments_by_task`** - Перевіряє отримання коментарів для задачі
- **`test_get_comment_by_id`** - Перевіряє отримання коментаря за ID
- **`test_get_comment_by_id_not_found`** - Перевіряє обробку неіснуючого коментаря
- **`test_create_comment`** - Перевіряє створення коментаря
- **`test_update_comment`** - Перевіряє оновлення коментаря
- **`test_delete_comment`** - Перевіряє видалення коментаря

## Integration Tests (Інтеграційне тестування)

### `tests/integration/test_integration_api.py`

#### TestAuthAPI
- **`test_register_user`** - Перевіряє реєстрацію користувача через API, валідацію відповіді, відсутність пароля в відповіді
- **`test_register_duplicate_username`** - Перевіряє відхилення реєстрації з дублікатом username
- **`test_register_duplicate_email`** - Перевіряє відхилення реєстрації з дублікатом email
- **`test_login_success`** - Перевіряє успішний логін через API та отримання токена
- **`test_login_wrong_password`** - Перевіряє відхилення логіну з неправильним паролем
- **`test_login_nonexistent_user`** - Перевіряє відхилення логіну неіснуючого користувача
- **`test_login_inactive_user`** - Перевіряє відхилення логіну неактивного користувача
- **`test_get_current_user_info`** - Перевіряє отримання інформації про поточного користувача через /api/auth/me
- **`test_get_current_user_unauthenticated`** - Перевіряє відхилення запиту /api/auth/me без авторизації

#### TestTasksAPI
- **`test_create_task_authenticated`** - Перевіряє створення задачі авторизованим користувачем
- **`test_create_task_unauthenticated`** - Перевіряє відхилення створення задачі без авторизації
- **`test_get_tasks_authenticated`** - Перевіряє отримання списку задач авторизованим користувачем
- **`test_update_task`** - Перевіряє оновлення задачі через API
- **`test_delete_task`** - Перевіряє видалення задачі через API

#### TestKanbanAPI
- **`test_get_kanban_board`** - Перевіряє отримання канбан дошки з організацією задач за статусами
- **`test_move_task_in_kanban`** - Перевіряє переміщення задачі між колонками канбан дошки

### `tests/integration/test_comments_api.py`

#### TestCommentsAPI
- **`test_get_task_comments`** - Перевіряє отримання коментарів для задачі
- **`test_get_comments_task_not_found`** - Перевіряє обробку неіснуючої задачі при отриманні коментарів
- **`test_get_comments_unauthorized_access`** - Перевіряє, що користувач не може отримати коментарі до чужої задачі
- **`test_create_comment`** - Перевіряє створення коментаря
- **`test_create_comment_task_not_found`** - Перевіряє обробку неіснуючої задачі при створенні коментаря
- **`test_update_comment`** - Перевіряє оновлення коментаря
- **`test_update_comment_not_found`** - Перевіряє обробку неіснуючого коментаря при оновленні
- **`test_update_comment_unauthorized`** - Перевіряє, що користувач не може оновити чужий коментар
- **`test_delete_comment`** - Перевіряє видалення коментаря
- **`test_delete_comment_not_found`** - Перевіряє обробку неіснуючого коментаря при видаленні
- **`test_delete_comment_as_manager`** - Перевіряє, що менеджер може видалити будь-який коментар

### `tests/integration/test_categories_api.py`

#### TestCategoriesAPI
- **`test_get_categories`** - Перевіряє отримання всіх категорій користувача
- **`test_create_category`** - Перевіряє створення категорії
- **`test_get_category_by_id`** - Перевіряє отримання категорії за ID
- **`test_get_category_not_found`** - Перевіряє обробку неіснуючої категорії
- **`test_get_category_unauthorized`** - Перевіряє, що користувач не може отримати чужу категорію
- **`test_delete_category`** - Перевіряє видалення категорії
- **`test_delete_category_not_found`** - Перевіряє обробку неіснуючої категорії при видаленні

### `tests/integration/test_tags_api.py`

#### TestTagsAPI
- **`test_get_tags`** - Перевіряє отримання всіх тегів користувача
- **`test_create_tag`** - Перевіряє створення тега
- **`test_create_duplicate_tag`** - Перевіряє створення дублікату тега (повинен повернути існуючий)
- **`test_get_tag_by_id`** - Перевіряє отримання тега за ID
- **`test_get_tag_not_found`** - Перевіряє обробку неіснуючого тега
- **`test_get_tag_unauthorized`** - Перевіряє, що користувач не може отримати чужий тег
- **`test_delete_tag`** - Перевіряє видалення тега
- **`test_delete_tag_not_found`** - Перевіряє обробку неіснуючого тега при видаленні

### `tests/integration/test_main_endpoints.py`

#### TestMainEndpoints
- **`test_root_endpoint`** - Перевіряє кореневий endpoint API (/)
- **`test_health_check`** - Перевіряє health check endpoint (/health)

#### TestExceptionHandlers
- **`test_http_exception_handler_via_404`** - Перевіряє HTTPException handler через 404 відповідь
- **`test_http_exception_handler_via_401`** - Перевіряє HTTPException handler через 401 відповідь
- **`test_validation_exception_handler`** - Перевіряє validation exception handler через невалідний запит

### `tests/integration/test_tasks_endpoints_extended.py`

#### TestTasksEndpointsExtended
- **`test_get_todo_tasks`** - Перевіряє отримання TODO задач (призначених поточному користувачу)
- **`test_get_todo_tasks_filtered_by_status`** - Перевіряє отримання TODO задач з фільтром за статусом
- **`test_get_tasks_with_filters`** - Перевіряє отримання задач з різними фільтрами (статус, сортування, пошук)
- **`test_create_task_with_category`** - Перевіряє створення задачі з категорією
- **`test_create_task_with_tags`** - Перевіряє створення задачі з тегами
- **`test_update_task_with_assignment`** - Перевіряє оновлення задачі з призначенням користувача
- **`test_delete_task`** - Перевіряє видалення задачі

### `tests/integration/test_auth_extended.py`

#### TestAuthExtended
- **`test_register_with_password_too_long`** - Перевіряє реєстрацію з паролем понад 72 байти
- **`test_register_with_exception_handling`** - Перевіряє обробку помилок при реєстрації
- **`test_login_with_inactive_user`** - Перевіряє логін неактивного користувача
- **`test_get_current_user_info_endpoint`** - Перевіряє endpoint /api/auth/me

### `tests/integration/test_database_integration.py`

#### TestDatabaseIntegration
- **`test_get_db_generator`** - Перевіряє dependency get_db для отримання DB сесії
- **`test_get_db_closes_connection`** - Перевіряє, що get_db закриває з'єднання правильно
- **`test_init_db_creates_tables`** - Перевіряє, що init_db створює всі необхідні таблиці

### `tests/integration/test_repositories_integration.py`

#### TestUserRepositoryIntegration
- **`test_user_repository_get_by_id`** - Перевіряє UserRepository.get_by_id
- **`test_user_repository_get_by_id_not_found`** - Перевіряє UserRepository.get_by_id з неіснуючим користувачем
- **`test_user_repository_authenticate`** - Перевіряє UserRepository.authenticate (правильний та неправильний пароль)
- **`test_user_repository_is_active`** - Перевіряє UserRepository.is_active

#### TestTaskRepositoryIntegration
- **`test_task_repository_delete`** - Перевіряє TaskRepository.delete
- **`test_task_repository_get_all_with_filters`** - Перевіряє TaskRepository.get_all з різними фільтрами

### `tests/integration/test_api.py`

- **`test_root_endpoint`** - Перевіряє кореневий endpoint API
- **`test_health_check`** - Перевіряє health check endpoint
- **`test_create_task_requires_auth`** - Перевіряє, що створення задачі вимагає авторизації
- **`test_get_tasks_requires_auth`** - Перевіряє, що отримання списку задач вимагає авторизації
- **`test_get_task_by_id_requires_auth`** - Перевіряє, що отримання задачі за ID вимагає авторизації
- **`test_get_task_not_found_requires_auth`** - Перевіряє, що отримання неіснуючої задачі вимагає авторизації
- **`test_update_task_requires_auth`** - Перевіряє, що оновлення задачі вимагає авторизації
- **`test_delete_task_requires_auth`** - Перевіряє, що видалення задачі вимагає авторизації
- **`test_delete_task_not_found_requires_auth`** - Перевіряє, що видалення неіснуючої задачі вимагає авторизації
- **`test_filter_tasks_by_status_requires_auth`** - Перевіряє, що фільтрація задач вимагає авторизації
- **`test_get_stats_requires_auth`** - Перевіряє, що отримання статистики вимагає авторизації
- **`test_create_task_validation_requires_auth`** - Перевіряє, що валідація при створенні задачі вимагає авторизації

## Functional Tests (Функціональне тестування)

### `tests/functional/test_functional_frontend.py`

#### TestFrontendWorkflow
- **`test_user_registration_and_login_flow`** - Перевіряє повний workflow реєстрації та логіну користувача
- **`test_task_creation_and_management_flow`** - Перевіряє повний workflow створення, оновлення та видалення задачі
- **`test_kanban_workflow`** - Перевіряє повний workflow роботи з канбан дошкою (створення задач, переміщення між колонками)
- **`test_filtering_and_search_workflow`** - Перевіряє фільтрацію та пошук задач (за статусом, сортування, пошук за назвою)
- **`test_statistics_workflow`** - Перевіряє отримання статистики по задачах

## Security Tests (Тести безпеки)

### `tests/security/test_security_penetration.py`

#### TestSecurity
- **`test_sql_injection_protection`** - Перевіряє захист від SQL ін'єкцій (спроба виконати SQL команди через параметри запиту)
- **`test_xss_protection`** - Перевіряє захист від XSS атак (спроба вставити JavaScript код)
- **`test_unauthorized_access`** - Перевіряє, що неавторизовані користувачі не можуть отримати доступ до захищених endpoints
- **`test_invalid_token`** - Перевіряє відхилення невалідних та прострочених токенів
- **`test_token_tampering`** - Перевіряє відхилення підроблених токенів (зміна payload або secret key)
- **`test_brute_force_protection`** - Перевіряє базовий захист від brute force атак (множинні спроби логіну)
- **`test_password_hash_not_exposed`** - Перевіряє, що хеші паролів не розкриваються в API відповідях
- **`test_cors_headers`** - Перевіряє наявність CORS заголовків
- **`test_sensitive_data_in_logs`** - Перевіряє, що чутливі дані (паролі) не потрапляють в логи
- **`test_rate_limiting_basic`** - Перевіряє базове rate limiting (якщо реалізовано)

#### TestInputValidation
- **`test_oversized_input`** - Перевіряє захист від надмірно великих вводів (спроба створити задачу з дуже довгою назвою)
- **`test_special_characters`** - Перевіряє обробку спеціальних символів в задачах

#### TestIDOR (Insecure Direct Object Reference)
- **`test_idor_task_access`** - Перевіряє, що користувачі не можуть отримати доступ до чужих задач (GET, PUT, DELETE)
- **`test_idor_comment_access`** - Перевіряє, що користувачі не можуть отримати доступ до коментарів чужих задач
- **`test_idor_user_info_access`** - Перевіряє, що користувачі не можуть отримати доступ до інформації інших користувачів

#### TestCSRF (Cross-Site Request Forgery)
- **`test_csrf_token_validation`** - Перевіряє CSRF захист (якщо реалізовано) - state-changing операції вимагають авторизації
- **`test_csrf_same_origin_policy`** - Перевіряє same-origin policy концепції

#### TestConfiguration
- **`test_debug_mode_disabled`** - Перевіряє, що debug mode вимкнено (помилки не розкривають stack traces)
- **`test_error_messages_not_revealing`** - Перевіряє, що повідомлення про помилки не розкривають системну інформацію
- **`test_cors_configuration`** - Перевіряє правильну конфігурацію CORS
- **`test_security_headers`** - Перевіряє наявність security headers (X-Content-Type-Options, X-Frame-Options тощо)
- **`test_secret_key_not_exposed`** - Перевіряє, що секретні ключі не розкриваються в відповідях
- **`test_database_connection_string_not_exposed`** - Перевіряє, що рядки підключення до БД не розкриваються в помилках

## Load Tests (Навантажувальні тести)

### `tests/load/test_load.py`

- **Locust load tests** - Перевіряє продуктивність API під навантаженням (кількість одночасних користувачів, час відповіді)

## UI Tests (Тестування UI)

### `frontend/tests/ui_test.spec.js`

- **Playwright UI tests** - Перевіряє UI компоненти, взаємодію користувача з інтерфейсом, візуальні елементи та поведінку

