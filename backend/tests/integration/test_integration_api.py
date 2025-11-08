"""Integration tests for API endpoints"""
import pytest
from fastapi.testclient import TestClient
from app.repositories.user_repository import UserRepository


class TestAuthAPI:
    """Integration tests for authentication endpoints"""
    
    def test_register_user(self, client, test_db):
        """Test user registration"""
        response = client.post("/api/auth/register", json={
            "username": "newuser",
            "email": "newuser@example.com",
            "password": "password123",
            "full_name": "New User"
        })
        
        assert response.status_code == 201
        data = response.json()
        assert data["username"] == "newuser"
        assert data["email"] == "newuser@example.com"
        assert "id" in data
        assert "hashed_password" not in data  # Password should not be in response
    
    def test_register_duplicate_username(self, client, test_db):
        """Test registration with duplicate username"""
        # Create first user
        client.post("/api/auth/register", json={
            "username": "duplicate",
            "email": "first@example.com",
            "password": "password123"
        })
        
        # Try to register with same username
        response = client.post("/api/auth/register", json={
            "username": "duplicate",
            "email": "second@example.com",
            "password": "password123"
        })
        
        assert response.status_code == 400
    
    def test_login_success(self, client, test_db):
        """Test successful login"""
        # Register user first
        client.post("/api/auth/register", json={
            "username": "loginuser",
            "email": "login@example.com",
            "password": "password123"
        })
        
        # Login
        response = client.post("/api/auth/login", json={
            "username": "loginuser",
            "password": "password123"
        })
        
        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert "token_type" in data
        assert data["token_type"] == "bearer"
        assert "user" in data
    
    def test_login_wrong_password(self, client, test_db):
        """Test login with wrong password"""
        # Register user first
        client.post("/api/auth/register", json={
            "username": "loginuser",
            "email": "login@example.com",
            "password": "correct_password"
        })
        
        # Try to login with wrong password
        response = client.post("/api/auth/login", json={
            "username": "loginuser",
            "password": "wrong_password"
        })
        
        assert response.status_code == 401
    
    def test_login_nonexistent_user(self, client, test_db):
        """Test login with non-existent user"""
        response = client.post("/api/auth/login", json={
            "username": "nonexistent",
            "password": "password123"
        })
        
        assert response.status_code == 401
    
    def test_register_duplicate_email(self, client, test_db):
        """Test registration with duplicate email"""
        # Create first user
        client.post("/api/auth/register", json={
            "username": "first",
            "email": "duplicate@example.com",
            "password": "password123"
        })
        
        # Try to register with same email
        response = client.post("/api/auth/register", json={
            "username": "second",
            "email": "duplicate@example.com",
            "password": "password123"
        })
        
        assert response.status_code == 400
    
    def test_get_current_user_info(self, client, test_db):
        """Test getting current user information"""
        # Register and login
        client.post("/api/auth/register", json={
            "username": "meuser",
            "email": "me@example.com",
            "password": "password123",
            "full_name": "Me User"
        })
        login_response = client.post("/api/auth/login", json={
            "username": "meuser",
            "password": "password123"
        })
        token = login_response.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}
        
        # Get current user info
        response = client.get("/api/auth/me", headers=headers)
        assert response.status_code == 200
        user = response.json()
        assert user["username"] == "meuser"
        assert user["email"] == "me@example.com"
        assert user["full_name"] == "Me User"
    
    def test_get_current_user_unauthenticated(self, client, test_db):
        """Test getting current user without authentication"""
        response = client.get("/api/auth/me")
        assert response.status_code == 401
    
    def test_login_inactive_user(self, client, test_db):
        """Test login with inactive user"""
        # Register user
        from app.repositories.user_repository import UserRepository
        user = UserRepository.create(
            test_db,
            username="inactive",
            email="inactive@example.com",
            password="password123"
        )
        user.is_active = False
        test_db.commit()
        
        # Try to login
        response = client.post("/api/auth/login", json={
            "username": "inactive",
            "password": "password123"
        })
        
        assert response.status_code == 403


class TestTasksAPI:
    """Integration tests for tasks endpoints"""
    
    def test_create_task_authenticated(self, client, test_db):
        """Test creating task with authentication"""
        # Register and login
        client.post("/api/auth/register", json={
            "username": "taskuser",
            "email": "task@example.com",
            "password": "password123"
        })
        
        login_response = client.post("/api/auth/login", json={
            "username": "taskuser",
            "password": "password123"
        })
        token = login_response.json()["access_token"]
        
        # Create task
        response = client.post(
            "/api/tasks",
            json={
                "title": "Authenticated Task",
                "description": "Test Description",
                "priority": "high"
            },
            headers={"Authorization": f"Bearer {token}"}
        )
        
        assert response.status_code == 201
        data = response.json()
        assert data["title"] == "Authenticated Task"
        assert data["priority"] == "high"
    
    def test_create_task_unauthenticated(self, client, test_db):
        """Test creating task without authentication"""
        response = client.post("/api/tasks", json={
            "title": "Unauthenticated Task",
            "priority": "high"
        })
        
        assert response.status_code == 401
    
    def test_get_tasks_authenticated(self, client, test_db):
        """Test getting tasks with authentication"""
        # Register and login
        client.post("/api/auth/register", json={
            "username": "taskuser",
            "email": "task@example.com",
            "password": "password123"
        })
        
        login_response = client.post("/api/auth/login", json={
            "username": "taskuser",
            "password": "password123"
        })
        token = login_response.json()["access_token"]
        
        # Create tasks
        client.post(
            "/api/tasks",
            json={"title": "Task 1", "priority": "high"},
            headers={"Authorization": f"Bearer {token}"}
        )
        client.post(
            "/api/tasks",
            json={"title": "Task 2", "priority": "medium"},
            headers={"Authorization": f"Bearer {token}"}
        )
        
        # Get tasks
        response = client.get(
            "/api/tasks",
            headers={"Authorization": f"Bearer {token}"}
        )
        
        assert response.status_code == 200
        tasks = response.json()
        assert len(tasks) == 2
    
    def test_update_task(self, client, test_db):
        """Test updating task"""
        # Register and login
        client.post("/api/auth/register", json={
            "username": "taskuser",
            "email": "task@example.com",
            "password": "password123"
        })
        
        login_response = client.post("/api/auth/login", json={
            "username": "taskuser",
            "password": "password123"
        })
        token = login_response.json()["access_token"]
        
        # Create task
        create_response = client.post(
            "/api/tasks",
            json={"title": "Original Title", "priority": "low"},
            headers={"Authorization": f"Bearer {token}"}
        )
        task_id = create_response.json()["id"]
        
        # Update task
        update_response = client.put(
            f"/api/tasks/{task_id}",
            json={
                "title": "Updated Title",
                "status": "in_progress",
                "priority": "high"
            },
            headers={"Authorization": f"Bearer {token}"}
        )
        
        assert update_response.status_code == 200
        data = update_response.json()
        assert data["title"] == "Updated Title"
        assert data["status"] == "in_progress"
        assert data["priority"] == "high"
    
    def test_delete_task(self, client, test_db):
        """Test deleting task"""
        # Register and login
        client.post("/api/auth/register", json={
            "username": "taskuser",
            "email": "task@example.com",
            "password": "password123"
        })
        
        login_response = client.post("/api/auth/login", json={
            "username": "taskuser",
            "password": "password123"
        })
        token = login_response.json()["access_token"]
        
        # Create task
        create_response = client.post(
            "/api/tasks",
            json={"title": "To Delete", "priority": "medium"},
            headers={"Authorization": f"Bearer {token}"}
        )
        task_id = create_response.json()["id"]
        
        # Delete task
        delete_response = client.delete(
            f"/api/tasks/{task_id}",
            headers={"Authorization": f"Bearer {token}"}
        )
        
        assert delete_response.status_code == 204
        
        # Verify task is deleted
        get_response = client.get(
            f"/api/tasks/{task_id}",
            headers={"Authorization": f"Bearer {token}"}
        )
        assert get_response.status_code == 404


class TestKanbanAPI:
    """Integration tests for Kanban endpoints"""
    
    def test_get_kanban_board(self, client, test_db):
        """Test getting Kanban board"""
        # Register and login
        client.post("/api/auth/register", json={
            "username": "kanbanuser",
            "email": "kanban@example.com",
            "password": "password123"
        })
        
        login_response = client.post("/api/auth/login", json={
            "username": "kanbanuser",
            "password": "password123"
        })
        token = login_response.json()["access_token"]
        
        # Create tasks with different statuses
        client.post(
            "/api/tasks",
            json={"title": "Pending Task", "status": "pending"},
            headers={"Authorization": f"Bearer {token}"}
        )
        task2_response = client.post(
            "/api/tasks",
            json={"title": "In Progress Task", "status": "pending"},
            headers={"Authorization": f"Bearer {token}"}
        )
        task2_id = task2_response.json()["id"]
        client.put(
            f"/api/tasks/{task2_id}",
            json={"status": "in_progress"},
            headers={"Authorization": f"Bearer {token}"}
        )
        task3_response = client.post(
            "/api/tasks",
            json={"title": "Completed Task", "status": "pending"},
            headers={"Authorization": f"Bearer {token}"}
        )
        task3_id = task3_response.json()["id"]
        client.put(
            f"/api/tasks/{task3_id}",
            json={"status": "completed"},
            headers={"Authorization": f"Bearer {token}"}
        )
        
        # Get Kanban board
        response = client.get(
            "/api/kanban/board",
            headers={"Authorization": f"Bearer {token}"}
        )
        
        assert response.status_code == 200
        board = response.json()
        assert "pending" in board
        assert "in_progress" in board
        assert "completed" in board
        assert len(board["pending"]) >= 1
        assert len(board["in_progress"]) >= 1
        assert len(board["completed"]) >= 1
    
    def test_move_task_in_kanban(self, client, test_db):
        """Test moving task in Kanban board"""
        # Register and login
        client.post("/api/auth/register", json={
            "username": "kanbanuser",
            "email": "kanban@example.com",
            "password": "password123"
        })
        
        login_response = client.post("/api/auth/login", json={
            "username": "kanbanuser",
            "password": "password123"
        })
        token = login_response.json()["access_token"]
        
        # Create task
        create_response = client.post(
            "/api/tasks",
            json={"title": "Movable Task", "status": "pending"},
            headers={"Authorization": f"Bearer {token}"}
        )
        task_id = create_response.json()["id"]
        
        # Move task to in_progress
        move_response = client.patch(
            f"/api/kanban/tasks/{task_id}/move?new_status=in_progress&new_position=0",
            headers={"Authorization": f"Bearer {token}"}
        )
        
        assert move_response.status_code == 200
        data = move_response.json()
        assert data["status"] == "in_progress"
        
        # Verify in Kanban board
        board_response = client.get(
            "/api/kanban/board",
            headers={"Authorization": f"Bearer {token}"}
        )
        board = board_response.json()
        assert any(t["id"] == task_id for t in board["in_progress"])

