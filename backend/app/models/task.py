"""Task model with enhanced features"""
from sqlalchemy import Column, String, DateTime, ForeignKey, Table, Text, Integer
from sqlalchemy.orm import relationship
import uuid
from datetime import datetime
from app.database import Base
from app.models.base import GUID

# Association table for many-to-many relationship between tasks and tags
task_tags = Table(
    'task_tags',
    Base.metadata,
    Column('task_id', GUID(), ForeignKey('tasks.id'), primary_key=True),
    Column('tag_id', GUID(), ForeignKey('tags.id'), primary_key=True)
)

class TaskModel(Base):
    """Enhanced task model with assignment and subtasks"""
    __tablename__ = "tasks"
    
    id = Column(GUID(), primary_key=True, default=uuid.uuid4)
    title = Column(String(200), nullable=False, index=True)
    description = Column(Text, nullable=True)
    status = Column(String(20), default="pending", nullable=False, index=True)
    priority = Column(String(20), default="medium", nullable=False)
    due_date = Column(DateTime, nullable=True)  # Deadline for task
    user_id = Column(GUID(), ForeignKey('users.id'), nullable=False, index=True)  # Owner
    assigned_to_id = Column(GUID(), ForeignKey('users.id'), nullable=True, index=True)  # Assigned user
    category_id = Column(GUID(), ForeignKey('categories.id'), nullable=True, index=True)
    project_id = Column(GUID(), ForeignKey('projects.id'), nullable=True, index=True)
    parent_task_id = Column(GUID(), ForeignKey('tasks.id'), nullable=True)  # For subtasks
    position = Column(Integer, default=0, nullable=False)  # For Kanban ordering
    created_at = Column(DateTime, default=datetime.now, nullable=False)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now, nullable=False)
    
    # Relationships
    owner = relationship("User", foreign_keys=[user_id], back_populates="tasks")
    assigned_to_user = relationship("User", foreign_keys=[assigned_to_id], back_populates="assigned_tasks")
    category = relationship("Category", back_populates="tasks")
    tags = relationship("Tag", secondary=task_tags, back_populates="tasks")
    project = relationship("Project", back_populates="tasks")
    parent_task = relationship("TaskModel", remote_side=[id], back_populates="subtasks")
    subtasks = relationship("TaskModel", back_populates="parent_task", cascade="all, delete-orphan")
    comments = relationship("Comment", back_populates="task", cascade="all, delete-orphan", order_by="Comment.created_at")
    
    def __repr__(self):
        return f"<Task(id={self.id}, title='{self.title}', status='{self.status}')>"

class Category(Base):
    """Category model for organizing tasks"""
    __tablename__ = "categories"
    
    id = Column(GUID(), primary_key=True, default=uuid.uuid4)
    name = Column(String(50), nullable=False, unique=True)
    color = Column(String(7), default="#4f46e5", nullable=False)  # Hex color
    user_id = Column(GUID(), ForeignKey('users.id'), nullable=False, index=True)
    created_at = Column(DateTime, default=datetime.now, nullable=False)
    
    # Relationships
    user = relationship("User")
    tasks = relationship("TaskModel", back_populates="category")
    
    def __repr__(self):
        return f"<Category(id={self.id}, name='{self.name}')>"

class Tag(Base):
    """Tag model for tagging tasks"""
    __tablename__ = "tags"
    
    id = Column(GUID(), primary_key=True, default=uuid.uuid4)
    name = Column(String(30), nullable=False, unique=True)
    user_id = Column(GUID(), ForeignKey('users.id'), nullable=False, index=True)
    created_at = Column(DateTime, default=datetime.now, nullable=False)
    
    # Relationships
    user = relationship("User")
    tasks = relationship("TaskModel", secondary=task_tags, back_populates="tags")
    
    def __repr__(self):
        return f"<Tag(id={self.id}, name='{self.name}')>"

class Project(Base):
    """Project model for team collaboration"""
    __tablename__ = "projects"
    
    id = Column(GUID(), primary_key=True, default=uuid.uuid4)
    name = Column(String(100), nullable=False)
    description = Column(Text, nullable=True)
    created_by_id = Column(GUID(), ForeignKey('users.id'), nullable=False)
    created_at = Column(DateTime, default=datetime.now, nullable=False)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now, nullable=False)
    
    # Relationships
    creator = relationship("User")
    tasks = relationship("TaskModel", back_populates="project", cascade="all, delete-orphan")
    members = relationship("ProjectMember", back_populates="project", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<Project(id={self.id}, name='{self.name}')>"

class ProjectMember(Base):
    """Project membership model"""
    __tablename__ = "project_members"
    
    id = Column(GUID(), primary_key=True, default=uuid.uuid4)
    project_id = Column(GUID(), ForeignKey('projects.id'), nullable=False)
    user_id = Column(GUID(), ForeignKey('users.id'), nullable=False)
    role = Column(String(20), default="member", nullable=False)  # member, manager
    joined_at = Column(DateTime, default=datetime.now, nullable=False)
    
    # Relationships
    project = relationship("Project", back_populates="members")
    user = relationship("User", back_populates="project_memberships")
    
    def __repr__(self):
        return f"<ProjectMember(project_id={self.project_id}, user_id={self.user_id})>"

class Comment(Base):
    """Comment model for tasks"""
    __tablename__ = "comments"
    
    id = Column(GUID(), primary_key=True, default=uuid.uuid4)
    task_id = Column(GUID(), ForeignKey('tasks.id'), nullable=False, index=True)
    user_id = Column(GUID(), ForeignKey('users.id'), nullable=False)
    content = Column(Text, nullable=False)
    created_at = Column(DateTime, default=datetime.now, nullable=False)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now, nullable=False)
    
    # Relationships
    task = relationship("TaskModel", back_populates="comments")
    author = relationship("User", back_populates="comments")
    
    def __repr__(self):
        return f"<Comment(id={self.id}, task_id={self.task_id})>"

