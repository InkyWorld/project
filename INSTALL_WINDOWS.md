# Інструкція з встановлення та запуску на Windows

## Вимоги

- Python 3.10 або новіше
- Poetry (менеджер залежностей Python) або pip
- Node.js 16+ та npm
- Git для Windows

## Встановлення

### 1. Клонування репозиторію

```cmd
git clone <repository-url>
cd project
```

### 2. Встановлення Backend

```cmd
cd backend

REM Встановити Poetry (якщо не встановлено)
(Invoke-WebRequest -Uri https://install.python-poetry.org -UseBasicParsing).Content | python -

REM Встановити залежності
poetry install

REM Або без Poetry
pip install -r requirements.txt
```

### 3. Встановлення Frontend

```cmd
cd ..\frontend

REM Встановити залежності
npm install
```

## Запуск

### Запуск Backend

**Варіант 1: Через Poetry**

```cmd
cd backend
poetry run uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

**Варіант 2: Без Poetry**

```cmd
cd backend
python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

**Варіант 3: Через скрипт (якщо є)**

```cmd
cd backend
.\start.bat
```

Backend буде доступний на `http://localhost:8000`

### Запуск Frontend

**Варіант 1: Через npm**

```cmd
cd frontend
npm start
```

**Варіант 2: Через Node.js напряму**

```cmd
cd frontend
node server.js
```

**Варіант 3: Через скрипт**

```cmd
cd frontend
.\start.bat
```

Frontend буде доступний на `http://localhost:8080`

## Запуск через скрипти

### Створити start.bat для Backend

Створіть файл `backend\start.bat`:

```batch
@echo off
echo Starting Task Manager Backend...
cd /d %~dp0
poetry run uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
pause
```

### Створити start.bat для Frontend

Створіть файл `frontend\start.bat`:

```batch
@echo off
echo Starting Task Manager Frontend...
cd /d %~dp0
call npm install
call npm start
pause
```

## Перевірка роботи

1. Відкрийте браузер і перейдіть на `http://localhost:8080`
2. Зареєструйте нового користувача або увійдіть
3. Створіть задачу для перевірки функціональності

## Налаштування

### Зміна портів

**Backend:**
- Змініть порт в команді запуску: `--port 8001`

**Frontend:**
- Відредагуйте `frontend\server.js` та змініть `const port = 8080;`
- Відредагуйте `frontend\config.js` та змініть `window.API_BASE_URL` якщо backend на іншому порту

### Зміна бази даних

- Відредагуйте `backend\app\core\config.py` та змініть `DATABASE_URL`

## Розв'язання проблем

### Помилка "Port already in use"

```cmd
REM Знайти процес на порту 8000
netstat -ano | findstr :8000

REM Зупинити процес (замініть <PID> на номер процесу)
taskkill /PID <PID> /F
```

### Помилка "Poetry not found"

```powershell
# Встановити Poetry
(Invoke-WebRequest -Uri https://install.python-poetry.org -UseBasicParsing).Content | python -

# Додати до PATH (можливо потрібно перезапустити термінал)
$env:Path += ";$env:USERPROFILE\.local\bin"
```

### Помилка "npm not found"

1. Завантажте Node.js з https://nodejs.org/
2. Встановіть Node.js (npm встановиться автоматично)
3. Перезапустіть термінал

### Помилка "Python not found"

1. Завантажте Python з https://www.python.org/downloads/
2. Під час встановлення обов'язково оберіть "Add Python to PATH"
3. Перезапустіть термінал

## Запуск як Windows Service

### Використання NSSM (Non-Sucking Service Manager)

1. Завантажте NSSM з https://nssm.cc/download
2. Розпакуйте в папку (наприклад, `C:\nssm`)

**Створити сервіс для Backend:**

```cmd
cd C:\nssm\win64
nssm install TaskManagerBackend
```

В налаштуваннях вкажіть:
- Path: `C:\Python\python.exe` (або шлях до python)
- Startup directory: `C:\path\to\project\backend`
- Arguments: `-m uvicorn app.main:app --host 127.0.0.1 --port 8000`

**Створити сервіс для Frontend:**

```cmd
nssm install TaskManagerFrontend
```

В налаштуваннях вкажіть:
- Path: `C:\Program Files\nodejs\node.exe` (або шлях до node)
- Startup directory: `C:\path\to\project\frontend`
- Arguments: `server.js`

**Запустити сервіси:**

```cmd
nssm start TaskManagerBackend
nssm start TaskManagerFrontend
```

