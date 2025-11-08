# Схема бази даних

## Огляд

База даних використовує SQLite і містить наступні таблиці:

## Таблиці

### 1. `users` - Користувачі

| Колонка ---------|       Тип       |                    Опис                                     |
|------------------|-----------------|-------------------------------------------------------------|
| `id`             | GUID (CHAR(36)) | Унікальний ідентифікатор користувача (Primary Key)          |
| `username`       | VARCHAR(50)     | Унікальне ім'я користувача (Indexed)                        |
| `email`          | VARCHAR(100)    | Унікальна електронна адреса (Indexed)                       |
| `hashed_password`| VARCHAR(255)    | Хешований пароль (bcrypt)                                   |
| `full_name`      | VARCHAR(100)    | Повне ім'я користувача (опціонально)                        |
| `role`           | VARCHAR(20)     | Роль: `user`, `manager`, `admin` (за замовчуванням: `user`) |
| `is_active`      | BOOLEAN         | Чи активний користувач (за замовчуванням: `true`)           |
| `created_at`     | DATETIME        | Дата та час створення                                       |
| `updated_at`     | DATETIME        | Дата та час останнього оновлення                            |

**Зв'язки:**
- `tasks` - задачі, створені користувачем (owner)
- `assigned_tasks` - задачі, призначені користувачу
- `comments` - коментарі користувача
- `project_memberships` - членство в проектах

### 2. `tasks` - Задачі

| Колонка            | Тип             | Опис                                                                                     |
|--------------------|-----------------|------------------------------------------------------------------------------------------|
| `id`               | GUID (CHAR(36)) | Унікальний ідентифікатор задачі (**Primary Key**)                                        |
| `title`            | VARCHAR(200)    | Назва задачі (**Indexed**)                                                               |
| `description`      | TEXT            | Опис задачі (опціонально)                                                                |
| `status`           | VARCHAR(20)     | Статус: `pending`, `in_progress`, `completed` (за замовчуванням: `pending`, **Indexed**) |
| `priority`         | VARCHAR(20)     | Пріоритет: `low`, `medium`, `high` (за замовчуванням: `medium`)                          |
| `due_date`         | DATETIME        | Термін виконання (опціонально)                                                           |
| `user_id`          | GUID (CHAR(36)) | ID власника задачі (**Foreign Key →** `users.id`, **Indexed**)                           |
| `assigned_to_id`   | GUID (CHAR(36)) | ID призначеного користувача (**Foreign Key →** `users.id`, **Indexed**, опціонально)     |
| `category_id`      | GUID (CHAR(36)) | ID категорії (**Foreign Key →** `categories.id`, **Indexed**, опціонально)               |
| `project_id`       | GUID (CHAR(36)) | ID проекту (**Foreign Key →** `projects.id`, опціонально)                                |
| `parent_task_id`   | GUID (CHAR(36)) | ID батьківської задачі (**Foreign Key →** `tasks.id`, опціонально)                       |
| `position`         | INTEGER         | Позиція для сортування в Kanban (за замовчуванням: `0`)                                  |
| `created_at`       | DATETIME        | Дата та час створення                                                                    |
| `updated_at`       | DATETIME        | Дата та час останнього оновлення                                                         |


**Зв'язки:**
- `owner` - користувач, який створив задачу
- `assigned_to_user` - користувач, якому призначена задача
- `category` - категорія задачі
- `tags` - теги задачі (many-to-many через `task_tags`)
- `project` - проект, до якого належить задача
- `parent_task` - батьківська задача (для підзадач)
- `subtasks` - підзадачі
- `comments` - коментарі до задачі

### 3. `categories` - Категорії

| Колонка      | Тип             | Опис                                                                 |
|--------------|-----------------|----------------------------------------------------------------------|
| `id`         | GUID (CHAR(36)) | Унікальний ідентифікатор категорії (**Primary Key**)                 |
| `name`       | VARCHAR(50)     | Назва категорії (**Unique**)                                         |
| `color`      | VARCHAR(7)      | Колір у форматі HEX (за замовчуванням: `#4f46e5`)                    |
| `user_id`    | GUID (CHAR(36)) | ID користувача-власника (**Foreign Key →** `users.id`, **Indexed**)  |
| `created_at` | DATETIME        | Дата та час створення                                                |


**Зв'язки:**
- `user` - користувач, який створив категорію
- `tasks` - задачі цієї категорії

### 4. `tags` - Теги

| Колонка      | Тип             | Опис                                                                |
|--------------|-----------------|---------------------------------------------------------------------|
| `id`         | GUID (CHAR(36)) | Унікальний ідентифікатор тегу (**Primary Key**)                    |
| `name`       | VARCHAR(30)     | Назва тегу (**Unique**)                                             |
| `user_id`    | GUID (CHAR(36)) | ID користувача-власника (**Foreign Key →** `users.id`, **Indexed**) |
| `created_at` | DATETIME        | Дата та час створення                                               |


**Зв'язки:**
- `user` - користувач, який створив тег
- `tasks` - задачі з цим тегом (many-to-many через `task_tags`)

### 5. `task_tags` - Зв'язок задач та тегів (Many-to-Many)

| Колонка    | Тип             | Опис                                                  |
|------------|-----------------|-------------------------------------------------------|
| `task_id`  | GUID (CHAR(36)) | ID задачі (**Foreign Key →** `tasks.id`, **Primary Key**) |
| `tag_id`   | GUID (CHAR(36)) | ID тегу (**Foreign Key →** `tags.id`, **Primary Key**)    |


### 6. `projects` - Проекти

| Колонка         | Тип             | Опис                                                            |
|-----------------|-----------------|-----------------------------------------------------------------|
| `id`            | GUID (CHAR(36)) | Унікальний ідентифікатор проекту (**Primary Key**)              |
| `name`          | VARCHAR(100)    | Назва проекту                                                   |
| `description`   | TEXT            | Опис проекту (опціонально)                                      |
| `created_by_id` | GUID (CHAR(36)) | ID користувача-створювача (**Foreign Key →** `users.id`)        |
| `created_at`    | DATETIME        | Дата та час створення                                           |
| `updated_at`    | DATETIME        | Дата та час останнього оновлення                                |


**Зв'язки:**
- `creator` - користувач, який створив проект
- `tasks` - задачі проекту
- `members` - учасники проекту

### 7. `project_members` - Учасники проектів

| Колонка      | Тип             | Опис                                                            |
|--------------|-----------------|-----------------------------------------------------------------|
| `id`         | GUID (CHAR(36)) | Унікальний ідентифікатор (**Primary Key**)                      |
| `project_id` | GUID (CHAR(36)) | ID проекту (**Foreign Key →** `projects.id`)                    |
| `user_id`    | GUID (CHAR(36)) | ID користувача (**Foreign Key →** `users.id`)                   |
| `role`       | VARCHAR(20)     | Роль: `member`, `manager` (за замовчуванням: `member`)          |
| `joined_at`  | DATETIME        | Дата та час приєднання                                           |


**Зв'язки:**
- `project` - проект
- `user` - користувач

### 8. `comments` - Коментарі до задач

| Колонка      | Тип             | Опис                                                            |
|--------------|-----------------|-----------------------------------------------------------------|
| `id`         | GUID (CHAR(36)) | Унікальний ідентифікатор коментаря (**Primary Key**)            |
| `task_id`    | GUID (CHAR(36)) | ID задачі (**Foreign Key →** `tasks.id`, **Indexed**)            |
| `user_id`    | GUID (CHAR(36)) | ID автора коментаря (**Foreign Key →** `users.id`)              |
| `content`    | TEXT            | Текст коментаря                                                 |
| `created_at` | DATETIME        | Дата та час створення                                           |
| `updated_at` | DATETIME        | Дата та час останнього оновлення                                |


**Зв'язки:**
- `task` - задача, до якої належить коментар
- `author` - автор коментаря

## Діаграма зв'язків

```
users
  ├── tasks (owner)
  ├── assigned_tasks
  ├── comments
  └── project_memberships

tasks
  ├── owner (user_id → users)
  ├── assigned_to_user (assigned_to_id → users)
  ├── category (category_id → categories)
  ├── project (project_id → projects)
  ├── parent_task (parent_task_id → tasks)
  ├── subtasks (self-reference)
  ├── tags (many-to-many через task_tags)
  └── comments

categories
  ├── user (user_id → users)
  └── tasks

tags
  ├── user (user_id → users)
  └── tasks (many-to-many через task_tags)

projects
  ├── creator (created_by_id → users)
  ├── tasks
  └── members

project_members
  ├── project (project_id → projects)
  └── user (user_id → users)

comments
  ├── task (task_id → tasks)
  └── author (user_id → users)
```

## Індекси

Для оптимізації запитів створені наступні індекси:

- `users.username` - для швидкого пошуку за ім'ям користувача
- `users.email` - для швидкого пошуку за email
- `tasks.user_id` - для фільтрації задач за власником
- `tasks.assigned_to_id` - для фільтрації задач за призначеним користувачем
- `tasks.status` - для фільтрації задач за статусом
- `tasks.category_id` - для фільтрації задач за категорією
- `comments.task_id` - для швидкого отримання коментарів до задачі

## Обмеження та валідація

- `users.username` - унікальне, не NULL
- `users.email` - унікальне, не NULL
- `users.role` - один з: `user`, `manager`, `admin`
- `tasks.status` - один з: `pending`, `in_progress`, `completed`
- `tasks.priority` - один з: `low`, `medium`, `high`
- `categories.name` - унікальне
- `tags.name` - унікальне
- `project_members.role` - один з: `member`, `manager`

## Каскадні операції

- При видаленні користувача видаляються всі його задачі, коментарі та членства в проектах
- При видаленні задачі видаляються всі її підзадачі та коментарі
- При видаленні проекту видаляються всі його задачі та учасники
- При видаленні категорії задачі не видаляються, але `category_id` стає NULL

