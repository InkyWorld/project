import pytest
from uuid import uuid4

def test_root_endpoint(client):
    """Тест кореневого ендпоінту"""
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert "message" in data
    assert data["message"] == "Task Manager API"

def test_health_check(client):
    """Тест перевірки здоров'я сервісу"""
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert "timestamp" in data

def test_create_task_requires_auth(client):
    """Тест створення задачі вимагає автентифікації"""
    task_data = {
        "title": "Test Task",
        "description": "Test Description",
        "priority": "high"
    }
    response = client.post("/api/tasks", json=task_data)
    # Should require authentication
    assert response.status_code == 401

def test_get_tasks_requires_auth(client):
    """Тест отримання списку задач вимагає автентифікації"""
    response = client.get("/api/tasks")
    # Should require authentication
    assert response.status_code == 401

def test_get_task_by_id_requires_auth(client):
    """Тест отримання задачі за ID вимагає автентифікації"""
    from uuid import uuid4
    task_id = str(uuid4())
    response = client.get(f"/api/tasks/{task_id}")
    # Should require authentication
    assert response.status_code == 401

def test_get_task_not_found_requires_auth(client):
    """Тест отримання неіснуючої задачі вимагає автентифікації"""
    fake_id = str(uuid4())
    response = client.get(f"/api/tasks/{fake_id}")
    # Should require authentication first
    assert response.status_code == 401

def test_update_task_requires_auth(client):
    """Тест оновлення задачі вимагає автентифікації"""
    from uuid import uuid4
    task_id = str(uuid4())
    update_data = {
        "title": "Updated Title",
        "status": "in_progress",
        "priority": "high"
    }
    response = client.put(f"/api/tasks/{task_id}", json=update_data)
    # Should require authentication
    assert response.status_code == 401

def test_delete_task_requires_auth(client):
    """Тест видалення задачі вимагає автентифікації"""
    from uuid import uuid4
    task_id = str(uuid4())
    response = client.delete(f"/api/tasks/{task_id}")
    # Should require authentication
    assert response.status_code == 401

def test_delete_task_not_found_requires_auth(client):
    """Тест видалення неіснуючої задачі вимагає автентифікації"""
    fake_id = str(uuid4())
    response = client.delete(f"/api/tasks/{fake_id}")
    # Should require authentication first
    assert response.status_code == 401

def test_filter_tasks_by_status_requires_auth(client):
    """Тест фільтрації задач за статусом вимагає автентифікації"""
    response = client.get("/api/tasks?status=pending")
    # Should require authentication
    assert response.status_code == 401

def test_get_stats_requires_auth(client):
    """Тест отримання статистики вимагає автентифікації"""
    response = client.get("/api/tasks/stats/summary")
    # Should require authentication
    assert response.status_code == 401

def test_create_task_validation_requires_auth(client):
    """Тест валідації при створенні задачі вимагає автентифікації"""
    # Порожній title - але спочатку потрібна автентифікація
    response = client.post("/api/tasks", json={"title": "", "priority": "medium"})
    assert response.status_code == 401
    
    # Невірний priority - але спочатку потрібна автентифікація
    response = client.post("/api/tasks", json={"title": "Valid Title", "priority": "invalid"})
    assert response.status_code == 401

