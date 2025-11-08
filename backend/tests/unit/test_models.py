"""Unit tests for database models"""
import pytest
from uuid import uuid4
from datetime import datetime
from app.models.user import User
from app.models.task import TaskModel
from app.models.base import GUID


class TestUserModel:
    """Tests for User model"""
    
    def test_create_user(self, test_db):
        """Test user creation"""
        user = User(
            username="testuser",
            email="test@example.com",
            hashed_password="hashed_password",
            full_name="Test User",
            role="user"
        )
        test_db.add(user)
        test_db.commit()
        
        assert user.id is not None
        assert user.username == "testuser"
        assert user.email == "test@example.com"
        assert user.role == "user"
        assert user.is_active is True
        assert user.created_at is not None
    
    def test_user_is_admin(self, test_db):
        """Test is_admin method"""
        admin_user = User(
            username="admin",
            email="admin@example.com",
            hashed_password="hashed",
            role="admin"
        )
        test_db.add(admin_user)
        test_db.commit()
        
        assert admin_user.is_admin() is True
        assert admin_user.is_manager() is True
    
    def test_user_is_manager(self, test_db):
        """Test is_manager method"""
        manager_user = User(
            username="manager",
            email="manager@example.com",
            hashed_password="hashed",
            role="manager"
        )
        test_db.add(manager_user)
        test_db.commit()
        
        assert manager_user.is_manager() is True
        assert manager_user.is_admin() is False
    
    def test_user_default_role(self, test_db):
        """Test default role is 'user'"""
        user = User(
            username="user",
            email="user@example.com",
            hashed_password="hashed"
        )
        test_db.add(user)
        test_db.commit()
        
        assert user.role == "user"
        assert user.is_admin() is False
        assert user.is_manager() is False
    
    def test_user_unique_username(self, test_db):
        """Test username uniqueness constraint"""
        user1 = User(
            username="unique_user",
            email="user1@example.com",
            hashed_password="hashed"
        )
        test_db.add(user1)
        test_db.commit()
        
        # Try to create another user with same username
        user2 = User(
            username="unique_user",
            email="user2@example.com",
            hashed_password="hashed"
        )
        test_db.add(user2)
        
        with pytest.raises(Exception):  # Should raise IntegrityError
            test_db.commit()


class TestTaskModel:
    """Tests for Task model"""
    
    def test_create_task(self, test_db):
        """Test task creation"""
        # Create user first
        user = User(
            username="taskowner",
            email="owner@example.com",
            hashed_password="hashed"
        )
        test_db.add(user)
        test_db.commit()
        
        task = TaskModel(
            title="Test Task",
            description="Test Description",
            priority="high",
            status="pending",
            user_id=user.id
        )
        test_db.add(task)
        test_db.commit()
        
        assert task.id is not None
        assert task.title == "Test Task"
        assert task.priority == "high"
        assert task.status == "pending"
        assert task.user_id == user.id
        assert task.created_at is not None
        assert task.position == 0
    
    def test_task_default_values(self, test_db):
        """Test task default values"""
        user = User(
            username="user",
            email="user@example.com",
            hashed_password="hashed"
        )
        test_db.add(user)
        test_db.commit()
        
        task = TaskModel(
            title="Default Task",
            user_id=user.id
        )
        test_db.add(task)
        test_db.commit()
        
        assert task.status == "pending"
        assert task.priority == "medium"
        assert task.position == 0
        assert task.description is None
    
    def test_task_assignment(self, test_db):
        """Test task assignment to user"""
        owner = User(
            username="owner",
            email="owner@example.com",
            hashed_password="hashed"
        )
        assignee = User(
            username="assignee",
            email="assignee@example.com",
            hashed_password="hashed"
        )
        test_db.add(owner)
        test_db.add(assignee)
        test_db.commit()
        
        task = TaskModel(
            title="Assigned Task",
            user_id=owner.id,
            assigned_to_id=assignee.id
        )
        test_db.add(task)
        test_db.commit()
        
        assert task.user_id == owner.id
        assert task.assigned_to_id == assignee.id

