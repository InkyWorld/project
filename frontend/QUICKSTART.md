# Швидкий старт - Frontend

## Встановлення та запуск

### 1. Встановити Node.js
Переконайтеся, що у вас встановлено Node.js (версія 14 або вище):
```bash
node --version
npm --version
```

### 2. Встановити залежності
```bash
cd frontend
npm install
```

### 3. Запустити сервер

#### Варіант A: Використовуючи npm scripts
```bash
npm start
```

#### Варіант B: Використовуючи Node.js сервер
```bash
node server.js
```

#### Варіант C: Використовуючи готові скрипти
- **Windows**: `start.bat`
- **Linux/Mac**: `./start.sh`

### 4. Відкрити браузер
Сервер буде доступний на: `http://localhost:8080`

## Налаштування

### Змінити API URL
Відредагуйте `config.js`:
```javascript
window.API_BASE_URL = 'http://localhost:8000'; // Адреса backend сервера
```

### Змінити порт
Відредагуйте `package.json` або `server.js`:
```json
"scripts": {
  "start": "http-server -p 3000 -c-1 --cors"
}
```

Або в `server.js`:
```javascript
const PORT = 3000; // Змінити порт
```

## Розробка

### Запуск з автовідкриттям браузера
```bash
npm run dev
```

### Перевірка помилок
Відкрийте консоль браузера (F12) для перегляду помилок та логів.

## Структура проекту

```
frontend/
├── index.html          # Головна сторінка
├── kanban.html         # Канбан дошка
├── login.html          # Вхід/Реєстрація
├── package.json        # NPM конфігурація
├── server.js           # Node.js сервер
├── config.js           # Конфігурація API
├── shared_state.js     # Спільний стан
├── auth.js             # Авторизація
├── app.js              # Логіка додатку
├── kanban.js           # Логіка канбан дошки
└── styles.css          # Стилі
```

## Troubleshooting

### Порт вже зайнятий
Якщо порт 8080 вже використовується, змініть його в `package.json` або `server.js`.

### CORS помилки
Переконайтеся, що backend налаштований для прийняття запитів з `http://localhost:8080`.

### Модулі не знайдено
Виконайте `npm install` для встановлення залежностей.

