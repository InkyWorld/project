# Навантажувальні тести з Locust

## Встановлення

```bash
cd backend
poetry add --group dev locust
# або
pip install locust
```

## Запуск

### Важливо!
**Всі команди Locust потрібно запускати з директорії `backend`!**

### 1. Запуск з веб-інтерфейсом

```bash
# Термінал 1: Запустити сервер
cd backend
poetry run uvicorn app.main:app --reload

# Термінал 2: Запустити Locust (з директорії backend!)
cd backend
locust -f tests/load/test_load.py --host=http://localhost:8000

# Відкрити http://localhost:8089 в браузері
```

### 2. Headless режим (для великого навантаження)

```bash
# Термінал 1: Запустити сервер
cd backend
poetry run uvicorn app.main:app --reload

# Термінал 2: Запустити Locust (з директорії backend!)
cd backend

# Базове навантаження: 100 користувачів, 10/сек, 5 хвилин
locust -f tests/load/test_load.py --host=http://localhost:8000 \
  --headless -u 100 -r 10 -t 5m

# Середнє навантаження: 500 користувачів, 50/сек, 10 хвилин
locust -f tests/load/test_load.py --host=http://localhost:8000 \
  --headless -u 500 -r 50 -t 10m

# Високе навантаження: 1000 користувачів, 100/сек, 15 хвилин
locust -f tests/load/test_load.py --host=http://localhost:8000 \
  --headless -u 1000 -r 100 -t 15m

# Екстремальне навантаження: 5000 користувачів, 200/сек, 30 хвилин
locust -f tests/load/test_load.py --host=http://localhost:8000 \
  --headless -u 5000 -r 200 -t 30m --html=load_test_report.html
```

### 3. Збереження результатів

```bash
cd backend

# HTML звіт
locust -f tests/load/test_load.py --host=http://localhost:8000 \
  --headless -u 1000 -r 100 -t 10m --html=load_test_report.html

# CSV результати
locust -f tests/load/test_load.py --host=http://localhost:8000 \
  --headless -u 1000 -r 100 -t 10m --csv=load_test_results
```

## Параметри

- `-u, --users` - кількість одночасних користувачів
- `-r, --spawn-rate` - швидкість створення користувачів (користувачів/секунду)
- `-t, --run-time` - тривалість тесту (формат: 10s, 5m, 1h)
- `--headless` - запуск без веб-інтерфейсу
- `--html` - збереження звіту в HTML файл
- `--csv` - збереження результатів в CSV файли
- `--user-class` - вибір класу користувача (TaskManagerUser, QuickTestUser, StressTestUser)

## Класи користувачів

- **TaskManagerUser** - стандартний користувач (wait_time: 1-3 сек)
- **QuickTestUser** - швидкий тест (wait_time: 0.5-1.5 сек)
- **StressTestUser** - стресовий тест (wait_time: 0.1-0.5 сек)

## Приклад використання StressTestUser

```bash
cd backend
locust -f tests/load/test_load.py --host=http://localhost:8000 \
  --headless -u 2000 -r 200 -t 20m --user-class=StressTestUser
```

## Рекомендації

1. **Почніть з малого:** Спочатку протестуйте з 10-50 користувачами
2. **Поступово збільшуйте:** Збільшуйте навантаження поступово (100 → 500 → 1000 → 5000)
3. **Моніторинг:** Спостерігайте за CPU, пам'яттю та мережею під час тестування
4. **База даних:** Переконайтеся, що БД може обробляти велику кількість запитів
5. **Таймаути:** Налаштуйте таймаути для запитів у конфігурації сервера

