"""Database configuration and setup"""
from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker
from app.core.config import settings

# Створюємо движок SQLite
engine = create_engine(
    settings.DATABASE_URL,
    connect_args={"check_same_thread": False},  # Потрібно для SQLite
    echo=False  # Встановіть True для виводу SQL запитів
)

# Створюємо фабрику сесій
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Базовий клас для моделей
Base = declarative_base()

def get_db():
    """Dependency для отримання DB сесії"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def init_db():
    """Ініціалізація бази даних - створює всі таблиці та виконує міграцію"""
    import sqlite3
    from pathlib import Path
    import os
    
    # Імпортуємо всі моделі для реєстрації
    from app.models.user import User
    from app.models.task import TaskModel, Category, Tag, Project, ProjectMember, Comment
    
    # Визначаємо шлях до БД
    db_url = settings.DATABASE_URL
    
    # Парсимо URL SQLite
    if db_url.startswith("sqlite:///"):
        db_path_str = db_url.replace("sqlite:///", "")
    elif db_url.startswith("sqlite://"):
        db_path_str = db_url.replace("sqlite://", "")
    else:
        db_path_str = db_url
    
    # Обробляємо відносні шляхи - перетворюємо в абсолютний
    if db_path_str.startswith("./"):
        db_path_str = db_path_str[2:]
    
    if os.path.isabs(db_path_str):
        db_path = Path(db_path_str)
    else:
        # Відносний шлях - відносно директорії, де запущено сервер
        db_path = Path(db_path_str).resolve()
    
    # Спочатку виконуємо міграцію, якщо БД вже існує
    # Це потрібно, щоб додати відсутні колонки ДО того, як SQLAlchemy почне їх використовувати
    if db_path.exists():
        try:
            conn = sqlite3.connect(db_path)
            cursor = conn.cursor()
            
            # Перевіряємо структуру таблиці users
            cursor.execute("PRAGMA table_info(users)")
            columns = [col[1] for col in cursor.fetchall()]
            
            # Додаємо role, якщо відсутня
            if 'role' not in columns:
                cursor.execute("ALTER TABLE users ADD COLUMN role VARCHAR(20) DEFAULT 'user'")
                cursor.execute("UPDATE users SET role = 'user' WHERE role IS NULL")
                conn.commit()
            
            # Перевіряємо структуру таблиці tasks
            cursor.execute("PRAGMA table_info(tasks)")
            task_columns = [col[1] for col in cursor.fetchall()]
            
            # Додаємо нові колонки до tasks
            migrations = [
                ('assigned_to_id', 'CHAR(36)'),
                ('project_id', 'CHAR(36)'),
                ('parent_task_id', 'CHAR(36)'),
                ('position', 'INTEGER DEFAULT 0'),
                ('due_date', 'DATETIME')
            ]
            
            for col_name, col_type in migrations:
                if col_name not in task_columns:
                    cursor.execute(f"ALTER TABLE tasks ADD COLUMN {col_name} {col_type}")
                    if col_name == 'position':
                        cursor.execute("UPDATE tasks SET position = 0 WHERE position IS NULL")
                    conn.commit()
            
            # Створюємо нові таблиці якщо не існують
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
            existing_tables = [row[0] for row in cursor.fetchall()]
            
            if 'projects' not in existing_tables:
                cursor.execute("""
                    CREATE TABLE projects (
                        id CHAR(36) PRIMARY KEY,
                        name VARCHAR(100) NOT NULL,
                        description TEXT,
                        created_by_id CHAR(36) NOT NULL,
                        created_at DATETIME NOT NULL,
                        updated_at DATETIME NOT NULL
                    )
                """)
                conn.commit()
            
            if 'project_members' not in existing_tables:
                cursor.execute("""
                    CREATE TABLE project_members (
                        id CHAR(36) PRIMARY KEY,
                        project_id CHAR(36) NOT NULL,
                        user_id CHAR(36) NOT NULL,
                        role VARCHAR(20) NOT NULL DEFAULT 'member',
                        joined_at DATETIME NOT NULL
                    )
                """)
                conn.commit()
            
            if 'comments' not in existing_tables:
                cursor.execute("""
                    CREATE TABLE comments (
                        id CHAR(36) PRIMARY KEY,
                        task_id CHAR(36) NOT NULL,
                        user_id CHAR(36) NOT NULL,
                        content TEXT NOT NULL,
                        created_at DATETIME NOT NULL,
                        updated_at DATETIME NOT NULL
                    )
                """)
                conn.commit()
            
            conn.close()
        except Exception as e:
            import traceback
            traceback.print_exc()
            raise
    
    # Створюємо всі таблиці (якщо БД не існує, вони створяться з усіма колонками)
    # Якщо БД існує, міграція вже виконана вище
    Base.metadata.create_all(bind=engine)

