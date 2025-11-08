# Технічна документація - Task Manager Prototype

## 1. Загальний опис системи

### 1.1 Призначення
Task Manager - це прототип веб-додатку для управління задачами. Система дозволяє користувачам створювати, редагувати, видаляти та відстежувати стан задач з різними пріоритетами.

### 1.2 Архітектура системи

```
┌─────────────┐         HTTP/REST            ┌─────────────┐
│  Frontend   │ ──────────────────────────>  │   Backend   │
│  (Browser)  │ <──────────────────────────  │   (FastAPI) │
│             │         JSON Response        │             │
└─────────────┘                              └─────────────┘
      │                                             │
      │                                             │
      └─────────────────┐                           │
                        │                           │
                   ┌────▼────┐                      │
                   │   DOM   │                      │
                   │  Events │                      │
                   └─────────┘                      │
                                              ┌─────▼─────┐
                                              │ In-Memory │
                                              │   Store   │
                                              └───────────┘
```

## 2. Backend Architecture

### 2.1 Технологічний стек

- **FastAPI**: Асинхронний веб-фреймворк
- **Pydantic**: Валідація та серіалізація даних
- **Uvicorn**: ASGI сервер
- **Poetry**: Управління залежностями

### 2.2 Структура даних

#### Модель Task
```python
class Task(BaseModel):
    id: UUID                    # Унікальний ідентифікатор
    title: str                   # Назва (1-200 символів)
    description: Optional[str]   # Опис (до 1000 символів)
    status: str                  # pending|in_progress|completed
    priority: str                # low|medium|high
    created_at: datetime         # Дата створення
    updated_at: datetime         # Дата оновлення
```

### 2.3 API Endpoints

#### 2.3.1 Створення задачі
```
POST /api/tasks
Content-Type: application/json

Request Body:
{
    "title": "string (required, 1-200 chars)",
    "description": "string (optional, max 1000 chars)",
    "priority": "low|medium|high (default: medium)"
}

Response: 201 Created
{
    "id": "uuid",
    "title": "...",
    "status": "pending",
    ...
}
```

#### 2.3.2 Отримання списку задач
```
GET /api/tasks?status={status}

Query Parameters:
- status (optional): pending|in_progress|completed

Response: 200 OK
[
    { "id": "...", "title": "...", ... },
    ...
]
```

#### 2.3.3 Оновлення задачі
```
PUT /api/tasks/{task_id}

Request Body (всі поля опціональні):
{
    "title": "string",
    "description": "string",
    "status": "pending|in_progress|completed",
    "priority": "low|medium|high"
}

Response: 200 OK
```

### 2.4 Валідація даних

Система використовує Pydantic для валідації:
- **Title**: Обов'язкове поле, 1-200 символів
- **Description**: Опціональне, до 1000 символів
- **Status**: Обмежений набір значень (pattern matching)
- **Priority**: Обмежений набір значень (pattern matching)

### 2.5 Обробка помилок

| HTTP код | Причина                                        |
|----------|------------------------------------------------|
| 200      | Успішна операція                               |
| 201      | Ресурс створено                                |
| 204      | Ресурс видалено                                |
| 400      | Невірний запит (напр. невірний статус фільтра) |
| 404      | Ресурс не знайдено                             |
| 422      | Помилка валідації                              |

## 3. Frontend Architecture

### 3.1 Технології

- **HTML5**: Структура сторінки
- **CSS3**: Стилізація (Grid, Flexbox, Custom Properties)
- **Vanilla JavaScript**: Без фреймворків, ES6+

### 3.2 Компоненти

#### 3.2.1 Форма створення задачі
- Валідація на клієнті
- AJAX запит до API
- Оновлення UI після створення

#### 3.2.2 Список задач
- Динамічне відображення
- Фільтрація за статусом
- Дії: редагування, видалення

#### 3.2.3 Статистика
- Автоматичне оновлення
- Візуалізація кількості задач

#### 3.2.4 Модальне вікно редагування
- Заповнення форми поточними даними
- Збереження змін

### 3.3 State Management

Frontend зберігає стан у змінних:
- `allTasks`: Масив усіх задач
- `currentFilter`: Поточний фільтр статусу

### 3.4 API Integration

```javascript
// Приклад використання
async function loadTasks() {
    const response = await fetch(`${API_BASE_URL}/api/tasks`);
    const tasks = await response.json();
    displayTasks(tasks);
}
```

## 4. Тестування

### 4.1 Стратегія тестування

1. **Unit тести**: Тестування окремих функцій
2. **Integration тести**: Тестування API endpoints
3. **Покриття**: 100% основних функцій

### 4.2 Набір тестів

- ✅ Створення задач
- ✅ Отримання задач
- ✅ Оновлення задач
- ✅ Видалення задач
- ✅ Фільтрація
- ✅ Статистика
- ✅ Валідація
- ✅ Обробка помилок

### 4.3 Запуск тестів

```bash
poetry run pytest -v
```

## 5. Впровадження та розгортання

### 5.1 Розробка

1. Backend: `poetry run uvicorn app.main:app --reload`
2. Frontend: Відкрити `index.html` або використати локальний сервер

### 5.2 Production (рекомендації)

1. **База даних**: PostgreSQL/MySQL замість in-memory
2. **Веб-сервер**: Nginx як reverse proxy
3. **Процеси**: systemd або supervisor для управління
4. **Безпека**: 
   - HTTPS
   - Аутентифікація
   - Rate limiting
   - CORS обмеження

## 6. База даних

### 6.1 SQLite

Прототип використовує SQLite як базу даних:
- **Файл БД**: `tasks.db` (створюється автоматично)
- **ORM**: SQLAlchemy для роботи з БД
- **Модель**: TaskModel з полями id, title, description, status, priority, created_at, updated_at

### 6.2 Структура таблиці tasks

```sql
CREATE TABLE tasks (
    id CHAR(36) PRIMARY KEY,
    title VARCHAR(200) NOT NULL,
    description VARCHAR(1000),
    status VARCHAR(20) NOT NULL DEFAULT 'pending',
    priority VARCHAR(20) NOT NULL DEFAULT 'medium',
    created_at DATETIME NOT NULL,
    updated_at DATETIME NOT NULL
);
```

## 7. Обмеження прототипу

1. **База даних**: SQLite (не оптимізована для одночасної роботи багатьох користувачів)
2. **Аутентифікація**: Відсутня (один користувач)
3. **Масштабування**: Не оптимізовано для великої кількості користувачів
4. **Міграції**: Відсутні (схема створюється автоматично)

## 8. Майбутні покращення

1. Перехід на PostgreSQL/MySQL для кращої продуктивності
2. Система користувачів та авторизація
3. Пагінація результатів
4. Пошук та сортування
5. Категорії та теги
6. Експорт даних
7. Сповіщення та дедаліни
8. API rate limiting
9. Кешування
10. Логування операцій

## 8. Залежності проекту

### Backend (pyproject.toml)
```
fastapi ^0.104.1
uvicorn[standard] ^0.24.0
pydantic ^2.5.0
python-multipart ^0.0.6
sqlalchemy ^2.0.23

pytest ^7.4.3 (dev)
pytest-asyncio ^0.21.1 (dev)
httpx ^0.25.2 (dev)
```

### Frontend
- Не має залежностей (vanilla JS)
- Використовує Fetch API (нативний)

## 9. Діаграми використання

### Створення задачі
```
User → Frontend Form → Validate → POST /api/tasks → Backend → 
Validate → Create Task → Return Task → Frontend → Update UI
```

### Редагування задачі
```
User → Click Edit → Open Modal → Fill Form → PUT /api/tasks/{id} → 
Backend → Update Task → Return Updated → Frontend → Close Modal → 
Refresh List
```

## 10. Безпека

### Поточний стан (прототип)
- ✅ CORS налаштовано для development
- ✅ Валідація вхідних даних
- ⚠️ Немає аутентифікації
- ⚠️ Немає rate limiting

### Рекомендації для production
- Додати JWT аутентифікацію
- Обмежити CORS до конкретних доменів
- Додати rate limiting
- Валідація на рівні БД
- Sanitization вхідних даних

---

**Версія документації**: 1.0  
**Дата створення**: 2025  
**Останнє оновлення**: 2025

