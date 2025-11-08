"""User model"""
from sqlalchemy import Column, String, DateTime, Boolean
from sqlalchemy.orm import relationship
import uuid
from datetime import datetime
from app.database import Base
from app.models.base import GUID

class User(Base):
    """User model with roles"""
    __tablename__ = "users"
    
    id = Column(GUID(), primary_key=True, default=uuid.uuid4)
    username = Column(String(50), unique=True, nullable=False, index=True)
    email = Column(String(100), unique=True, nullable=False, index=True)
    hashed_password = Column(String(255), nullable=False)
    full_name = Column(String(100), nullable=True)
    role = Column(String(20), default="user", nullable=False)  # user, manager, admin
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime, default=datetime.now, nullable=False)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now, nullable=False)
    
    # Relationships
    tasks = relationship("TaskModel", foreign_keys="TaskModel.user_id", back_populates="owner", cascade="all, delete-orphan")
    assigned_tasks = relationship("TaskModel", foreign_keys="TaskModel.assigned_to_id", back_populates="assigned_to_user")
    comments = relationship("Comment", back_populates="author", cascade="all, delete-orphan")
    project_memberships = relationship("ProjectMember", back_populates="user", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<User(id={self.id}, username='{self.username}', role='{self.role}')>"
    
    def is_admin(self):
        return self.role == "admin"
    
    def is_manager(self):
        return self.role in ["manager", "admin"]

