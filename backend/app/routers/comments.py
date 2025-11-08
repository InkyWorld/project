"""Comments router"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from uuid import UUID
from app.database import get_db
from app.schemas.comment import CommentCreate, CommentUpdate, CommentResponse
from app.repositories.comment_repository import CommentRepository
from app.repositories.task_repository import TaskRepository
from app.core.dependencies import get_current_user
from app.core.permissions import can_manage_task
from app.models.user import User

router = APIRouter(prefix="/api/comments", tags=["comments"])

@router.get("/task/{task_id}", response_model=List[CommentResponse])
def get_task_comments(
    task_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get all comments for a task"""
    from app.models.task import TaskModel
    task = db.query(TaskModel).filter(TaskModel.id == task_id).first()
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found"
        )
    
    if not can_manage_task(current_user, task.user_id, task.assigned_to_id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="No access to this task"
        )
    
    return CommentRepository.get_by_task(db, task_id)

@router.post("/task/{task_id}", response_model=CommentResponse, status_code=status.HTTP_201_CREATED)
def create_comment(
    task_id: UUID,
    comment_data: CommentCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Create new comment"""
    from app.models.task import TaskModel
    task = db.query(TaskModel).filter(TaskModel.id == task_id).first()
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found"
        )
    
    if not can_manage_task(current_user, task.user_id, task.assigned_to_id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="No access to this task"
        )
    
    return CommentRepository.create(db, task_id, current_user.id, comment_data.content)

@router.put("/{comment_id}", response_model=CommentResponse)
def update_comment(
    comment_id: UUID,
    comment_update: CommentUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Update comment"""
    comment = CommentRepository.get_by_id(db, comment_id)
    if not comment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Comment not found"
        )
    
    if str(comment.user_id) != str(current_user.id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Can only edit own comments"
        )
    
    return CommentRepository.update(db, comment, comment_update.content)

@router.delete("/{comment_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_comment(
    comment_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Delete comment"""
    comment = CommentRepository.get_by_id(db, comment_id)
    if not comment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Comment not found"
        )
    
    if str(comment.user_id) != str(current_user.id) and not current_user.is_manager():
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Can only delete own comments"
        )
    
    CommentRepository.delete(db, comment)
    return None

