# Frontend - Task Manager

## Запуск як окремий застосунок

### Варіант 1: Node.js HTTP Server (Рекомендовано)

```bash
# Встановити залежності
npm install

# Запустити сервер
npm start
```

Або використайте Node.js сервер напряму:
```bash
node server.js
```

Сервер запуститься на `http://localhost:8080`

### Варіант 2: http-server (NPM пакет)

```bash
# Встановити http-server
npm install

# Запустити сервер з автовідкриттям браузера
npm run dev

# Або просто запустити
npm start
```

### Варіант 3: Python HTTP Server (Альтернатива)

```bash
# Windows
python server.py

# Linux/Mac
python3 server.py
```

Або використайте готові скрипти:
- Windows: `start_server.bat`
- Linux/Mac: `./start_server.sh`

## Налаштування

### API URL

Змініть `API_BASE_URL` в файлі `config.js` якщо backend працює на іншому порту:

```javascript
window.API_BASE_URL = 'http://localhost:8000';
```

### CORS

Backend має бути налаштований для прийняття запитів з frontend. Переконайтеся що в `backend/app/core/config.py`:

```python
CORS_ORIGINS = ["http://localhost:8080", "*"]
```

## Структура проекту

```
frontend/
├── index.html          # Головна сторінка зі списком задач
├── kanban.html         # Канбан дошка
├── login.html          # Сторінка входу/реєстрації
├── styles.css          # Стилі
├── config.js           # Конфігурація (API URL)
├── shared_state.js     # Спільний стан між сторінками
├── auth.js             # Авторизація
├── app.js              # Логіка головної сторінки
├── kanban.js           # Логіка канбан дошки
└── server.py           # Python HTTP сервер
```

## Особливості

- **CORS підтримка**: Сервер автоматично додає CORS заголовки
- **Спільний стан**: Використовує `shared_state.js` для синхронізації між сторінками
- **Автоматичне оновлення**: Канбан дошка оновлюється автоматично при створенні/оновленні задач

## Вимоги

- Python 3.6+ (для server.py)
- Або Node.js (для http-server)
- Або PHP (для PHP built-in server)

## Розробка

Під час розробки можна використовувати Live Server в VS Code або будь-який інший HTTP сервер з підтримкою CORS.

