"""Users router"""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.schemas.auth import UserPublic
from app.core.dependencies import get_current_user
from app.models.user import User
from app.repositories.user_repository import UserRepository

router = APIRouter(prefix="/api/users", tags=["users"])

@router.get("", response_model=List[UserPublic])
def get_users(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get list of users (for task assignment)"""
    # Only managers and admins can see all users
    if current_user.is_manager():
        users = db.query(User).filter(User.is_active == True).all()
        return users
    else:
        # Regular users can only see themselves
        return [current_user]

