# API Документація

## Базовий URL

```
http://localhost:8000
```

## Аутентифікація

API використовує JWT (JSON Web Tokens) для аутентифікації. Після успішного входу, токен потрібно передавати в заголовку `Authorization`:

```
Authorization: Bearer <access_token>
```

## Endpoints

### Автентифікація (`/api/auth`)

#### POST `/api/auth/register`

Реєстрація нового користувача.

**Request Body:**
```json
{
  "username": "string (3-50 chars)",
  "email": "string (valid email)",
  "password": "string (min 6 chars, max 72 chars)",
  "full_name": "string (optional, max 100 chars)"
}
```

**Response:** `201 Created`
```json
{
  "id": "uuid",
  "username": "string",
  "email": "string",
  "full_name": "string | null",
  "role": "user",
  "is_active": true,
  "created_at": "datetime"
}
```

**Помилки:**
- `400` - Username або email вже зареєстровані
- `400` - Пароль занадто довгий (>72 символи)
- `422` - Помилка валідації

#### POST `/api/auth/login`

Вхід користувача.

**Request Body:**
```json
{
  "username": "string",
  "password": "string"
}
```

**Response:** `200 OK`
```json
{
  "access_token": "string",
  "token_type": "bearer",
  "user": {
    "id": "uuid",
    "username": "string",
    "email": "string",
    "full_name": "string | null",
    "role": "string",
    "is_active": true,
    "created_at": "datetime"
  }
}
```

**Помилки:**
- `401` - Невірний username або password
- `403` - Користувач неактивний

#### GET `/api/auth/me`

Отримати інформацію про поточного користувача.

**Headers:** `Authorization: Bearer <token>`

**Response:** `200 OK`
```json
{
  "id": "uuid",
  "username": "string",
  "email": "string",
  "full_name": "string | null",
  "role": "string",
  "is_active": true,
  "created_at": "datetime"
}
```

### Задачі (`/api/tasks`)

#### GET `/api/tasks`

Отримати список задач з фільтрами.

**Headers:** `Authorization: Bearer <token>`

**Query Parameters:**
- `status` (optional): `pending` | `in_progress` | `completed`
- `category_id` (optional): UUID категорії
- `tag_ids` (optional): Comma-separated UUID тегів
- `search` (optional): Пошук по назві та опису
- `sort_by` (optional): `created_at` | `priority` | `due_date`
- `sort_order` (optional): `asc` | `desc` (default: `desc`)

**Response:** `200 OK`
```json
[
  {
    "id": "uuid",
    "title": "string",
    "description": "string | null",
    "status": "pending | in_progress | completed",
    "priority": "low | medium | high",
    "due_date": "datetime | null",
    "user_id": "uuid",
    "assigned_to_id": "uuid | null",
    "project_id": "uuid | null",
    "parent_task_id": "uuid | null",
    "category": {
      "id": "uuid",
      "name": "string",
      "color": "#4f46e5"
    } | null,
    "tags": [
      {
        "id": "uuid",
        "name": "string"
      }
    ],
    "owner": {
      "id": "uuid",
      "username": "string",
      "full_name": "string | null",
      "email": "string"
    },
    "assigned_to_user": {
      "id": "uuid",
      "username": "string",
      "full_name": "string | null",
      "email": "string"
    } | null,
    "subtasks": [],
    "created_at": "datetime",
    "updated_at": "datetime"
  }
]
```

#### GET `/api/tasks/{task_id}`

Отримати задачу за ID.

**Headers:** `Authorization: Bearer <token>`

**Response:** `200 OK` - TaskResponse

**Помилки:**
- `404` - Задача не знайдена
- `403` - Немає доступу до задачі

#### POST `/api/tasks`

Створити нову задачу.

**Headers:** `Authorization: Bearer <token>`

**Request Body:**
```json
{
  "title": "string (1-200 chars)",
  "description": "string (optional, max 1000 chars)",
  "status": "pending | in_progress | completed (default: pending)",
  "priority": "low | medium | high (default: medium)",
  "due_date": "datetime | null",
  "category_id": "uuid | null",
  "tag_ids": ["uuid"] | [],
  "assigned_to_id": "uuid | null",
  "project_id": "uuid | null",
  "parent_task_id": "uuid | null"
}
```

**Response:** `201 Created` - TaskResponse

#### PUT `/api/tasks/{task_id}`

Оновити задачу.

**Headers:** `Authorization: Bearer <token>`

**Request Body:** (всі поля опціональні)
```json
{
  "title": "string",
  "description": "string | null",
  "status": "pending | in_progress | completed",
  "priority": "low | medium | high",
  "due_date": "datetime | null",
  "category_id": "uuid | null",
  "tag_ids": ["uuid"] | null,
  "assigned_to_id": "uuid | null",
  "project_id": "uuid | null",
  "position": "integer"
}
```

**Response:** `200 OK` - TaskResponse

**Помилки:**
- `404` - Задача не знайдена
- `403` - Немає доступу до задачі

#### DELETE `/api/tasks/{task_id}`

Видалити задачу.

**Headers:** `Authorization: Bearer <token>`

**Response:** `204 No Content`

**Помилки:**
- `404` - Задача не знайдена
- `403` - Немає доступу до задачі

#### GET `/api/tasks/stats/summary`

Отримати статистику задач.

**Headers:** `Authorization: Bearer <token>`

**Response:** `200 OK`
```json
{
  "total": 10,
  "by_status": {
    "pending": 5,
    "in_progress": 3,
    "completed": 2
  },
  "by_priority": {
    "low": 2,
    "medium": 5,
    "high": 3
  },
  "overdue": 1
}
```

### Kanban (`/api/kanban`)

#### GET `/api/kanban/board`

Отримати задачі організовані по статусах для Kanban дошки.

**Headers:** `Authorization: Bearer <token>`

**Query Parameters:**
- `project_id` (optional): UUID проекту

**Response:** `200 OK`
```json
{
  "pending": [TaskResponse, ...],
  "in_progress": [TaskResponse, ...],
  "completed": [TaskResponse, ...]
}
```

#### PATCH `/api/kanban/tasks/{task_id}/move`

Перемістити задачу в Kanban.

**Headers:** `Authorization: Bearer <token>`

**Query Parameters:**
- `new_status`: `pending` | `in_progress` | `completed`
- `new_position`: integer (default: 0)

**Response:** `200 OK` - TaskResponse

**Помилки:**
- `404` - Задача не знайдена
- `403` - Немає доступу до задачі
- `400` - Невірний статус

### Категорії (`/api/categories`)

#### GET `/api/categories`

Отримати всі категорії користувача.

**Headers:** `Authorization: Bearer <token>`

**Response:** `200 OK`
```json
[
  {
    "id": "uuid",
    "name": "string",
    "color": "#4f46e5",
    "created_at": "datetime"
  }
]
```

#### GET `/api/categories/{category_id}`

Отримати категорію за ID.

**Response:** `200 OK` - CategoryResponse

#### POST `/api/categories`

Створити нову категорію.

**Request Body:**
```json
{
  "name": "string (1-50 chars)",
  "color": "#4f46e5 (hex color)"
}
```

**Response:** `201 Created` - CategoryResponse

#### DELETE `/api/categories/{category_id}`

Видалити категорію.

**Response:** `204 No Content`

### Теги (`/api/tags`)

#### GET `/api/tags`

Отримати всі теги користувача.

**Response:** `200 OK`
```json
[
  {
    "id": "uuid",
    "name": "string",
    "created_at": "datetime"
  }
]
```

#### GET `/api/tags/{tag_id}`

Отримати тег за ID.

**Response:** `200 OK` - TagResponse

#### POST `/api/tags`

Створити новий тег.

**Request Body:**
```json
{
  "name": "string (1-30 chars)"
}
```

**Response:** `201 Created` - TagResponse

#### DELETE `/api/tags/{tag_id}`

Видалити тег.

**Response:** `204 No Content`

### Коментарі (`/api/comments`)

#### GET `/api/comments/task/{task_id}`

Отримати коментарі до задачі.

**Headers:** `Authorization: Bearer <token>`

**Response:** `200 OK`
```json
[
  {
    "id": "uuid",
    "task_id": "uuid",
    "user_id": "uuid",
    "content": "string",
    "created_at": "datetime",
    "updated_at": "datetime"
  }
]
```

#### POST `/api/comments/task/{task_id}`

Створити коментар до задачі.

**Request Body:**
```json
{
  "content": "string"
}
```

**Response:** `201 Created` - CommentResponse

#### PUT `/api/comments/{comment_id}`

Оновити коментар.

**Request Body:**
```json
{
  "content": "string"
}
```

**Response:** `200 OK` - CommentResponse

**Помилки:**
- `403` - Можна редагувати тільки свої коментарі

#### DELETE `/api/comments/{comment_id}`

Видалити коментар.

**Response:** `204 No Content`

**Помилки:**
- `403` - Можна видаляти тільки свої коментарі (або менеджер/адмін)

### Користувачі (`/api/users`)

#### GET `/api/users`

Отримати список користувачів (для призначення задач).

**Headers:** `Authorization: Bearer <token>`

**Response:** `200 OK`
```json
[
  {
    "id": "uuid",
    "username": "string",
    "full_name": "string | null",
    "role": "string"
  }
]
```

**Примітка:** Звичайні користувачі бачать тільки себе, менеджери та адміністратори бачать всіх активних користувачів.

## Коди помилок

- `200` - OK
- `201` - Created
- `204` - No Content
- `400` - Bad Request (помилка валідації або логіки)
- `401` - Unauthorized (не авторизовано)
- `403` - Forbidden (немає доступу)
- `404` - Not Found
- `422` - Unprocessable Entity (помилка валідації Pydantic)
- `500` - Internal Server Error

## Приклади використання

### cURL

```bash
# Реєстрація
curl -X POST http://localhost:8000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{"username":"user","email":"user@example.com","password":"password123"}'

# Вхід
curl -X POST http://localhost:8000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username":"user","password":"password123"}'

# Отримати задачі
curl -X GET http://localhost:8000/api/tasks \
  -H "Authorization: Bearer <token>"

# Створити задачу
curl -X POST http://localhost:8000/api/tasks \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{"title":"New Task","description":"Task description","priority":"high"}'
```

### JavaScript (Fetch API)

```javascript
// Вхід
const response = await fetch('http://localhost:8000/api/auth/login', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({ username: 'user', password: 'password123' })
});
const data = await response.json();
const token = data.access_token;

// Отримати задачі
const tasksResponse = await fetch('http://localhost:8000/api/tasks', {
  headers: { 'Authorization': `Bearer ${token}` }
});
const tasks = await tasksResponse.json();
```

## Swagger UI

Інтерактивна документація доступна за адресою:
```
http://localhost:8000/docs
```

## ReDoc

Альтернативна документація доступна за адресою:
```
http://localhost:8000/redoc
```

