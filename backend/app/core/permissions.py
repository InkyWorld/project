"""Permission utilities"""
from fastapi import HTTPException, status
from app.models.user import User

def require_admin(user: User):
    """Require admin role"""
    if not user.is_admin():
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required"
        )

def require_manager(user: User):
    """Require manager or admin role"""
    if not user.is_manager():
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Manager access required"
        )

def can_manage_task(user: User, task_owner_id, task_assigned_to_id=None):
    """Check if user can manage task"""
    if user.is_admin() or user.is_manager():
        return True
    if str(user.id) == str(task_owner_id):
        return True
    if task_assigned_to_id and str(user.id) == str(task_assigned_to_id):
        return True
    return False

