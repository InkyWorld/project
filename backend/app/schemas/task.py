"""Task schemas"""
from pydantic import BaseModel, Field, ConfigDict
from typing import Optional, List
from datetime import datetime
from uuid import UUID

class TagBase(BaseModel):
    """Base tag schema"""
    name: str = Field(..., min_length=1, max_length=30)

class TagCreate(TagBase):
    """Tag creation schema"""
    pass

class TagResponse(TagBase):
    """Tag response schema"""
    id: UUID
    created_at: datetime
    
    model_config = ConfigDict(from_attributes=True)

class CategoryBase(BaseModel):
    """Base category schema"""
    name: str = Field(..., min_length=1, max_length=50)
    color: str = Field(default="#4f46e5", pattern="^#[0-9A-Fa-f]{6}$")

class CategoryCreate(CategoryBase):
    """Category creation schema"""
    pass

class CategoryResponse(CategoryBase):
    """Category response schema"""
    id: UUID
    created_at: datetime
    
    model_config = ConfigDict(from_attributes=True)

class TaskBase(BaseModel):
    """Base task schema"""
    title: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = Field(None, max_length=1000)
    status: str = Field(default="pending", pattern="^(pending|in_progress|completed)$")
    priority: str = Field(default="medium", pattern="^(low|medium|high)$")
    due_date: Optional[datetime] = None

class TaskCreate(TaskBase):
    """Task creation schema"""
    category_id: Optional[UUID] = None
    tag_ids: Optional[List[UUID]] = []
    assigned_to_id: Optional[UUID] = None
    assigned_to_email: Optional[str] = None  # Alternative to assigned_to_id
    project_id: Optional[UUID] = None
    parent_task_id: Optional[UUID] = None  # For subtasks

class TaskUpdate(BaseModel):
    """Task update schema"""
    title: Optional[str] = Field(None, min_length=1, max_length=200)
    description: Optional[str] = None
    status: Optional[str] = Field(None, pattern="^(pending|in_progress|completed)$")
    priority: Optional[str] = Field(None, pattern="^(low|medium|high)$")
    due_date: Optional[datetime] = None
    category_id: Optional[UUID] = None
    tag_ids: Optional[List[UUID]] = None
    assigned_to_id: Optional[UUID] = None
    assigned_to_email: Optional[str] = None  # Alternative to assigned_to_id
    project_id: Optional[UUID] = None
    position: Optional[int] = None  # For Kanban ordering

class UserSimple(BaseModel):
    """Simple user schema for task owner/assignee"""
    id: UUID
    username: str
    full_name: Optional[str] = None
    email: str
    
    model_config = ConfigDict(from_attributes=True)

class TaskResponse(TaskBase):
    """Task response schema"""
    id: UUID
    user_id: UUID
    assigned_to_id: Optional[UUID] = None
    project_id: Optional[UUID] = None
    parent_task_id: Optional[UUID] = None
    category: Optional[CategoryResponse] = None
    tags: List[TagResponse] = []
    subtasks: List['TaskResponse'] = []
    owner: Optional[UserSimple] = None
    assigned_to_user: Optional[UserSimple] = None
    created_at: datetime
    updated_at: datetime
    
    model_config = ConfigDict(from_attributes=True)

# Forward reference for subtasks
TaskResponse.model_rebuild()

class ProjectBase(BaseModel):
    """Base project schema"""
    name: str = Field(..., min_length=1, max_length=100)
    description: Optional[str] = None

class ProjectCreate(ProjectBase):
    """Project creation schema"""
    pass

class ProjectResponse(ProjectBase):
    """Project response schema"""
    id: UUID
    created_by_id: UUID
    created_at: datetime
    updated_at: datetime
    
    model_config = ConfigDict(from_attributes=True)


