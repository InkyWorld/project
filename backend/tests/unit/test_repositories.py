"""Unit tests for repositories"""
import pytest
from uuid import uuid4
from app.repositories.user_repository import UserRepository
from app.repositories.task_repository import TaskRepository
from app.models.user import User
from app.models.task import TaskModel


class TestUserRepository:
    """Tests for UserRepository"""
    
    def test_create_user(self, test_db):
        """Test user creation via repository"""
        user = UserRepository.create(
            db=test_db,
            username="testuser",
            email="test@example.com",
            password="password123",
            full_name="Test User"
        )
        
        assert user.id is not None
        assert user.username == "testuser"
        assert user.email == "test@example.com"
        assert user.hashed_password != "password123"  # Should be hashed
        assert user.role == "user"
    
    def test_get_user_by_username(self, test_db):
        """Test getting user by username"""
        user = UserRepository.create(
            db=test_db,
            username="findme",
            email="findme@example.com",
            password="password123"
        )
        
        found_user = UserRepository.get_by_username(test_db, "findme")
        
        assert found_user is not None
        assert found_user.id == user.id
        assert found_user.username == "findme"
    
    def test_get_user_by_email(self, test_db):
        """Test getting user by email"""
        user = UserRepository.create(
            db=test_db,
            username="user",
            email="unique@example.com",
            password="password123"
        )
        
        found_user = UserRepository.get_by_email(test_db, "unique@example.com")
        
        assert found_user is not None
        assert found_user.id == user.id
        assert found_user.email == "unique@example.com"
    
    def test_authenticate_user(self, test_db):
        """Test user authentication"""
        user = UserRepository.create(
            db=test_db,
            username="authuser",
            email="auth@example.com",
            password="correct_password"
        )
        
        # Correct password
        authenticated = UserRepository.authenticate(
            test_db,
            username="authuser",
            password="correct_password"
        )
        assert authenticated is not None
        assert authenticated.id == user.id
        
        # Incorrect password
        authenticated = UserRepository.authenticate(
            test_db,
            username="authuser",
            password="wrong_password"
        )
        assert authenticated is None
    
    def test_user_not_found(self, test_db):
        """Test getting non-existent user"""
        user = UserRepository.get_by_username(test_db, "nonexistent")
        assert user is None


class TestTaskRepository:
    """Tests for TaskRepository"""
    
    def test_create_task(self, test_db):
        """Test task creation via repository"""
        user = UserRepository.create(
            db=test_db,
            username="taskuser",
            email="task@example.com",
            password="password123"
        )
        
        task = TaskRepository.create(
            db=test_db,
            user_id=user.id,
            title="Repository Task",
            description="Test Description",
            status="pending",
            priority="high",
            due_date=None,
            category_id=None,
            tag_ids=None
        )
        
        assert task.id is not None
        assert task.title == "Repository Task"
        assert task.priority == "high"
        assert task.status == "pending"
        assert task.user_id == user.id
    
    def test_get_task_by_id(self, test_db):
        """Test getting task by ID"""
        user = UserRepository.create(
            db=test_db,
            username="user",
            email="user@example.com",
            password="password123"
        )
        
        task = TaskRepository.create(
            db=test_db,
            user_id=user.id,
            title="Find Me",
            description=None,
            status="pending",
            priority="medium",
            due_date=None,
            category_id=None,
            tag_ids=[]
        )
        
        found_task = TaskRepository.get_by_id(test_db, task.id, user.id)
        
        assert found_task is not None
        assert found_task.id == task.id
        assert found_task.title == "Find Me"
    
    def test_get_all_tasks(self, test_db):
        """Test getting all tasks for user"""
        user = UserRepository.create(
            db=test_db,
            username="user",
            email="user@example.com",
            password="password123"
        )
        
        task1 = TaskRepository.create(
            db=test_db,
            user_id=user.id,
            title="Task 1",
            description=None,
            status="pending",
            priority="medium",
            due_date=None,
            category_id=None,
            tag_ids=None
        )
        task2 = TaskRepository.create(
            db=test_db,
            user_id=user.id,
            title="Task 2",
            description=None,
            status="pending",
            priority="medium",
            due_date=None,
            category_id=None,
            tag_ids=None
        )
        
        tasks = TaskRepository.get_all(test_db, user.id)
        
        assert len(tasks) == 2
        assert any(t.id == task1.id for t in tasks)
        assert any(t.id == task2.id for t in tasks)
    
    def test_filter_tasks_by_status(self, test_db):
        """Test filtering tasks by status"""
        user = UserRepository.create(
            db=test_db,
            username="user",
            email="user@example.com",
            password="password123"
        )
        
        task1 = TaskRepository.create(
            db=test_db,
            user_id=user.id,
            title="Pending Task",
            description=None,
            status="pending",
            priority="medium",
            due_date=None,
            category_id=None,
            tag_ids=None
        )
        task2 = TaskRepository.create(
            db=test_db,
            user_id=user.id,
            title="Completed Task",
            description=None,
            status="completed",
            priority="medium",
            due_date=None,
            category_id=None,
            tag_ids=None
        )
        
        pending_tasks = TaskRepository.get_all(test_db, user.id, status="pending")
        completed_tasks = TaskRepository.get_all(test_db, user.id, status="completed")
        
        assert len(pending_tasks) == 1
        assert pending_tasks[0].id == task1.id
        assert len(completed_tasks) == 1
        assert completed_tasks[0].id == task2.id
    
    def test_update_task(self, test_db):
        """Test updating task"""
        user = UserRepository.create(
            db=test_db,
            username="user",
            email="user@example.com",
            password="password123"
        )
        
        task = TaskRepository.create(
            db=test_db,
            user_id=user.id,
            title="Original Title",
            description=None,
            status="pending",
            priority="medium",
            due_date=None,
            category_id=None,
            tag_ids=None
        )
        
        updated_task = TaskRepository.update(
            db=test_db,
            task=task,
            title="Updated Title",
            status="in_progress"
        )
        
        assert updated_task.title == "Updated Title"
        assert updated_task.status == "in_progress"
    
    def test_delete_task(self, test_db):
        """Test deleting task"""
        user = UserRepository.create(
            db=test_db,
            username="user",
            email="user@example.com",
            password="password123"
        )
        
        task = TaskRepository.create(
            db=test_db,
            user_id=user.id,
            title="To Delete",
            description=None,
            status="pending",
            priority="medium",
            due_date=None,
            category_id=None,
            tag_ids=None
        )
        
        TaskRepository.delete(test_db, task)
        
        found_task = TaskRepository.get_by_id(test_db, task.id, user.id)
        assert found_task is None

