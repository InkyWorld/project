"""Kanban board router"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import Dict, List, Optional
from uuid import UUID
from app.database import get_db
from app.schemas.task import TaskResponse
from app.repositories.task_repository import TaskRepository
from app.core.dependencies import get_current_user
from app.models.user import User

router = APIRouter(prefix="/api/kanban", tags=["kanban"])

@router.get("/board", response_model=Dict[str, List[TaskResponse]])
def get_kanban_board(
    project_id: Optional[UUID] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get tasks organized by status for Kanban board"""
    from sqlalchemy.orm import joinedload
    from app.models.task import TaskModel
    
    # Get all tasks with eager loading of relationships
    query = db.query(TaskModel).options(
        joinedload(TaskModel.category),
        joinedload(TaskModel.tags),
        joinedload(TaskModel.owner),
        joinedload(TaskModel.assigned_to_user),
        joinedload(TaskModel.subtasks)
    ).filter(
        (TaskModel.user_id == current_user.id) | 
        (TaskModel.assigned_to_id == current_user.id)
    )
    
    # Filter by project if provided
    if project_id:
        query = query.filter(TaskModel.project_id == project_id)
    
    # Order by position
    tasks = query.order_by(TaskModel.position.asc(), TaskModel.created_at.desc()).all()
    
    # Organize by status
    board = {
        "pending": [],
        "in_progress": [],
        "completed": []
    }
    
    for task in tasks:
        if task.status in board:
            board[task.status].append(task)
    
    return board

@router.patch("/tasks/{task_id}/move", response_model=TaskResponse)
def move_task(
    task_id: UUID,
    new_status: str,
    new_position: int = 0,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Move task to new status and position in Kanban"""
    from app.models.task import TaskModel
    from sqlalchemy.orm import joinedload
    
    # Load task with all relationships
    task = db.query(TaskModel).options(
        joinedload(TaskModel.category),
        joinedload(TaskModel.tags),
        joinedload(TaskModel.owner),
        joinedload(TaskModel.assigned_to_user),
        joinedload(TaskModel.subtasks)
    ).filter(TaskModel.id == task_id).first()
    
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found"
        )
    
    # Check permissions
    from app.core.permissions import can_manage_task
    if not can_manage_task(current_user, task.user_id, task.assigned_to_id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="No access to this task"
        )
    
    if new_status not in ["pending", "in_progress", "completed"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid status"
        )
    
    # Update status and position
    old_status = task.status
    task.status = new_status
    task.position = new_position
    
    # Update positions of other tasks in the new column if needed
    if old_status != new_status:
        # Shift positions of tasks in the new column
        db.query(TaskModel).filter(
            TaskModel.status == new_status,
            TaskModel.id != task_id,
            TaskModel.position >= new_position
        ).update({TaskModel.position: TaskModel.position + 1})
    
    db.commit()
    db.refresh(task)
    
    return task

