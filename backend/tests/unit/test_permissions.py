"""Unit tests for permission utilities"""
import pytest
from fastapi import HTTPException
from app.core.permissions import require_admin, require_manager, can_manage_task
from app.models.user import User
from uuid import uuid4


class TestPermissions:
    """Tests for permission checking functions"""
    
    def test_require_admin_with_admin(self, test_db):
        """Test require_admin with admin user"""
        user = User(
            id=uuid4(),
            username="admin",
            email="admin@example.com",
            hashed_password="hashed",
            role="admin"
        )
        test_db.add(user)
        test_db.commit()
        
        # Should not raise exception
        require_admin(user)
    
    def test_require_admin_with_user(self, test_db):
        """Test require_admin with regular user"""
        user = User(
            id=uuid4(),
            username="user",
            email="user@example.com",
            hashed_password="hashed",
            role="user"
        )
        test_db.add(user)
        test_db.commit()
        
        # Should raise HTTPException
        with pytest.raises(HTTPException) as exc_info:
            require_admin(user)
        assert exc_info.value.status_code == 403
        assert "Admin access required" in str(exc_info.value.detail)
    
    def test_require_manager_with_manager(self, test_db):
        """Test require_manager with manager user"""
        user = User(
            id=uuid4(),
            username="manager",
            email="manager@example.com",
            hashed_password="hashed",
            role="manager"
        )
        test_db.add(user)
        test_db.commit()
        
        # Should not raise exception
        require_manager(user)
    
    def test_require_manager_with_admin(self, test_db):
        """Test require_manager with admin user (should pass)"""
        user = User(
            id=uuid4(),
            username="admin",
            email="admin@example.com",
            hashed_password="hashed",
            role="admin"
        )
        test_db.add(user)
        test_db.commit()
        
        # Admin should pass manager check
        require_manager(user)
    
    def test_require_manager_with_user(self, test_db):
        """Test require_manager with regular user"""
        user = User(
            id=uuid4(),
            username="user",
            email="user@example.com",
            hashed_password="hashed",
            role="user"
        )
        test_db.add(user)
        test_db.commit()
        
        # Should raise HTTPException
        with pytest.raises(HTTPException) as exc_info:
            require_manager(user)
        assert exc_info.value.status_code == 403
        assert "Manager access required" in str(exc_info.value.detail)
    
    def test_can_manage_task_as_admin(self, test_db):
        """Test can_manage_task with admin user"""
        admin = User(
            id=uuid4(),
            username="admin",
            email="admin@example.com",
            hashed_password="hashed",
            role="admin"
        )
        test_db.add(admin)
        test_db.commit()
        
        task_owner_id = uuid4()
        task_assigned_to_id = uuid4()
        
        # Admin should be able to manage any task
        assert can_manage_task(admin, task_owner_id, task_assigned_to_id) is True
    
    def test_can_manage_task_as_manager(self, test_db):
        """Test can_manage_task with manager user"""
        manager = User(
            id=uuid4(),
            username="manager",
            email="manager@example.com",
            hashed_password="hashed",
            role="manager"
        )
        test_db.add(manager)
        test_db.commit()
        
        task_owner_id = uuid4()
        task_assigned_to_id = uuid4()
        
        # Manager should be able to manage any task
        assert can_manage_task(manager, task_owner_id, task_assigned_to_id) is True
    
    def test_can_manage_task_as_owner(self, test_db):
        """Test can_manage_task when user is task owner"""
        user = User(
            id=uuid4(),
            username="owner",
            email="owner@example.com",
            hashed_password="hashed",
            role="user"
        )
        test_db.add(user)
        test_db.commit()
        
        task_owner_id = user.id
        task_assigned_to_id = uuid4()
        
        # Owner should be able to manage their task
        assert can_manage_task(user, task_owner_id, task_assigned_to_id) is True
    
    def test_can_manage_task_as_assigned(self, test_db):
        """Test can_manage_task when user is assigned to task"""
        user = User(
            id=uuid4(),
            username="assigned",
            email="assigned@example.com",
            hashed_password="hashed",
            role="user"
        )
        test_db.add(user)
        test_db.commit()
        
        task_owner_id = uuid4()
        task_assigned_to_id = user.id
        
        # Assigned user should be able to manage the task
        assert can_manage_task(user, task_owner_id, task_assigned_to_id) is True
    
    def test_can_manage_task_as_assigned_none(self, test_db):
        """Test can_manage_task when assigned_to_id is None"""
        user = User(
            id=uuid4(),
            username="user",
            email="user@example.com",
            hashed_password="hashed",
            role="user"
        )
        test_db.add(user)
        test_db.commit()
        
        task_owner_id = uuid4()
        task_assigned_to_id = None
        
        # User should not be able to manage task they don't own and aren't assigned to
        assert can_manage_task(user, task_owner_id, task_assigned_to_id) is False
    
    def test_can_manage_task_unauthorized(self, test_db):
        """Test can_manage_task when user has no relation to task"""
        user = User(
            id=uuid4(),
            username="user",
            email="user@example.com",
            hashed_password="hashed",
            role="user"
        )
        test_db.add(user)
        test_db.commit()
        
        task_owner_id = uuid4()
        task_assigned_to_id = uuid4()
        
        # User should not be able to manage task they don't own and aren't assigned to
        assert can_manage_task(user, task_owner_id, task_assigned_to_id) is False

