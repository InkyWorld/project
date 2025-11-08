 Інструкція з встановлення та запуску на Linux

## Вимоги

- Python 3.10 або новіше
- Poetry (менеджер залежностей Python)
- Node.js 16+ та npm
- Git

## Встановлення

### 1. Клонування репозиторію

```bash
git clone <repository-url>
cd project
```

### 2. Встановлення Backend

```bash
cd backend

# Встановити Poetry (якщо не встановлено)
curl -sSL https://install.python-poetry.org | python3 -

# Встановити залежності
poetry install

# Або без Poetry
pip3 install -r requirements.txt  # якщо є requirements.txt
```

### 3. Встановлення Frontend

```bash
cd ../frontend

# Встановити залежності
npm install
```

## Запуск

### Запуск Backend

```bash
cd backend

# З Poetry
poetry run uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# Або без Poetry
python3 -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Backend буде доступний на `http://localhost:8000`

### Запуск Frontend

```bash
cd frontend

# Запустити Node.js сервер
npm start

# Або напряму
node server.js
```

Frontend буде доступний на `http://localhost:8080`

## Перевірка роботи

1. Відкрийте браузер і перейдіть на `http://localhost:8080`
2. Зареєструйте нового користувача або увійдіть
3. Створіть задачу для перевірки функціональності

## Налаштування

### Зміна портів

**Backend:**
- Змініть порт в команді запуску: `--port 8001`

**Frontend:**
- Відредагуйте `frontend/server.js` та змініть `const port = 8080;`
- Відредагуйте `frontend/config.js` та змініть `window.API_BASE_URL` якщо backend на іншому порту

### Зміна бази даних

- Відредагуйте `backend/app/core/config.py` та змініть `DATABASE_URL`

## Розв'язання проблем

### Помилка "Port already in use"

```bash
# Знайти процес на порту 8000
lsof -i :8000

# Або
netstat -tulpn | grep 8000

# Зупинити процес
kill -9 <PID>
```

### Помилка "Poetry not found"

```bash
# Встановити Poetry
curl -sSL https://install.python-poetry.org | python3 -

# Додати до PATH
export PATH="$HOME/.local/bin:$PATH"
```

### Помилка "npm not found"

```bash
# Встановити Node.js через nvm
curl -o- https://raw.githubusercontent.com/nvm-sh/nvm/v0.39.0/install.sh | bash
source ~/.bashrc
nvm install 16
nvm use 16
```

## Автоматичний запуск (systemd)

### Створити сервіс для Backend

```bash
sudo nano /etc/systemd/system/task-manager-backend.service
```

```ini
[Unit]
Description=Task Manager Backend
After=network.target

[Service]
Type=simple
User=your-username
WorkingDirectory=/path/to/project/backend
ExecStart=/path/to/poetry run uvicorn app.main:app --host 0.0.0.0 --port 8000
Restart=always

[Install]
WantedBy=multi-user.target
```

```bash
sudo systemctl enable task-manager-backend
sudo systemctl start task-manager-backend
```

### Створити сервіс для Frontend

```bash
sudo nano /etc/systemd/system/task-manager-frontend.service
```

```ini
[Unit]
Description=Task Manager Frontend
After=network.target

[Service]
Type=simple
User=your-username
WorkingDirectory=/path/to/project/frontend
ExecStart=/usr/bin/node server.js
Restart=always

[Install]
WantedBy=multi-user.target
```

```bash
sudo systemctl enable task-manager-frontend
sudo systemctl start task-manager-frontend
```

