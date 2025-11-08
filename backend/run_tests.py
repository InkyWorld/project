#!/usr/bin/env python3
"""
Скрипт для запуску тестів та генерації звіту
"""
import subprocess
import sys
from datetime import datetime

def run_tests():
    """Запускає тести та виводить результати"""
    print("=" * 60)
    print("Запуск тестів Task Manager API")
    print(f"Час запуску: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 60)
    
    try:
        # Запускаємо pytest з детальним виводом
        result = subprocess.run(
            ["poetry", "run", "pytest", "-v", "--tb=short"],
            check=False
        )
        
        print("\n" + "=" * 60)
        if result.returncode == 0:
            print("✅ Всі тести пройдено успішно!")
        else:
            print("❌ Деякі тести не пройдено")
        print("=" * 60)
        
        return result.returncode == 0
    except FileNotFoundError:
        print("Помилка: Poetry не знайдено. Переконайтеся, що Poetry встановлено.")
        return False
    except Exception as e:
        print(f"Помилка при запуску тестів: {e}")
        return False

if __name__ == "__main__":
    success = run_tests()
    sys.exit(0 if success else 1)

