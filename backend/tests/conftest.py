"""Pytest configuration and fixtures"""
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
import os
import time
from pathlib import Path

from app.database import Base, get_db

# Імпортуємо всі моделі для реєстрації в Base.metadata
from app.models.user import User
from app.models.task import TaskModel, Category, Tag, Project, ProjectMember, Comment

# Тестова база даних
TEST_DATABASE_URL = "sqlite:///./test_tasks.db"

@pytest.fixture(scope="function")
def test_db():
    """Створює тестову базу даних для кожного тесту"""
    # Видаляємо стару тестову БД якщо існує
    test_db_path = Path("./test_tasks.db")
    
    # На Windows потрібно закрити всі connections перед видаленням
    if test_db_path.exists():
        try:
            test_db_path.unlink()
        except PermissionError:
            # Якщо файл заблокований, спробуємо через невелику затримку
            time.sleep(0.1)
            try:
                test_db_path.unlink()
            except PermissionError:
                # Якщо все ще заблокований, пропускаємо видалення
                pass
    
    # Створюємо тестову базу
    engine = create_engine(
        TEST_DATABASE_URL, 
        connect_args={"check_same_thread": False},
        pool_pre_ping=True
    )
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    
    # Створюємо всі таблиці (всі моделі вже імпортовані вище)
    Base.metadata.create_all(bind=engine)
    
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        # Закриваємо сесію
        db.close()
        # Закриваємо всі connections в engine
        engine.dispose()
        # Видаляємо таблиці після тесту
        Base.metadata.drop_all(bind=engine)
        # Додаткова затримка для Windows перед видаленням файлу
        time.sleep(0.1)
        # Видаляємо файл БД
        if test_db_path.exists():
            try:
                test_db_path.unlink()
            except PermissionError:
                # На Windows іноді файл все ще заблокований, пропускаємо
                pass

@pytest.fixture(scope="function")
def client(test_db):
    """Створює тестовий клієнт з підміною БД"""
    from fastapi.testclient import TestClient
    from app.main import app
    
    def override_get_db():
        try:
            yield test_db
        finally:
            pass
    
    app.dependency_overrides[get_db] = override_get_db
    
    with TestClient(app) as test_client:
        yield test_client
    
    app.dependency_overrides.clear()

