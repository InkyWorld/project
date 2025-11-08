"""Comment schemas"""
from pydantic import BaseModel, Field, ConfigDict
from typing import Optional
from datetime import datetime
from uuid import UUID
from app.schemas.auth import UserPublic

class CommentCreate(BaseModel):
    """Comment creation schema"""
    content: str = Field(..., min_length=1)

class CommentUpdate(BaseModel):
    """Comment update schema"""
    content: str = Field(..., min_length=1)

class CommentResponse(BaseModel):
    """Comment response schema"""
    id: UUID
    task_id: UUID
    content: str
    author: UserPublic
    created_at: datetime
    updated_at: datetime
    
    model_config = ConfigDict(from_attributes=True)

