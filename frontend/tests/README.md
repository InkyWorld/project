# Frontend UI Tests

Тести UI для Task Manager використовують Playwright.

## Встановлення

```bash
cd frontend
npm install
npx playwright install
```

## Запуск тестів

### Базовий запуск

```bash
cd frontend
npm test
```

### Інтерактивний режим (UI)

```bash
npm run test:ui
```

### Debug режим

```bash
npm run test:debug
```

### З відображенням браузера

```bash
npm run test:headed
```

### Перегляд звіту

```bash
npm run test:report
```

## Запуск конкретного тесту

```bash
npx playwright test ui_test.spec.js
npx playwright test -g "login"
```

## Запуск в конкретному браузері

```bash
npx playwright test --project=chromium
npx playwright test --project=firefox
npx playwright test --project=webkit
```

## Вимоги

Перед запуском тестів **ОБОВ'ЯЗКОВО** запустіть обидва сервери:

1. **Backend сервер (термінал 1):**
   ```bash
   cd backend
   poetry run uvicorn app.main:app --reload
   ```

2. **Frontend сервер (термінал 2):**
   ```bash
   cd frontend
   npm start
   ```

3. **Потім запустіть тести (термінал 3):**
   ```bash
   cd frontend
   npm test
   ```

## Автоматичний запуск серверів

Автоматичний запуск серверів через `webServer` в `playwright.config.js` зараз вимкнено (закоментовано), оскільки це може викликати проблеми на Windows. Краще запускати сервери вручну.

## Структура тестів

- `ui_test.spec.js` - основні UI тести для Task Manager

## Troubleshooting

### Помилка: "Cannot find module '@playwright/test'"

```bash
npm install -D @playwright/test
npx playwright install
```

### Помилка: "Server not running"

Переконайтеся, що backend та frontend сервери запущені, або дозвольте Playwright запустити їх автоматично (перевірте `playwright.config.js`).

### Тести не знаходять елементи

Переконайтеся, що:
- Frontend сервер працює на `http://localhost:8080`
- Backend сервер працює на `http://localhost:8000`
- Браузер може підключитися до цих адрес

