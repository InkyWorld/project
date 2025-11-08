"""Tasks router"""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session, joinedload
from typing import Optional, List
from uuid import UUID
from app.database import get_db
from app.schemas.task import TaskCreate, TaskUpdate, TaskResponse
from app.repositories.task_repository import TaskRepository
from app.repositories.category_repository import CategoryRepository
from app.core.dependencies import get_current_user
from app.models.user import User
from app.models.task import TaskModel

router = APIRouter(prefix="/api/tasks", tags=["tasks"])

@router.get("", response_model=List[TaskResponse])
def get_tasks(
    status: Optional[str] = Query(None, pattern="^(pending|in_progress|completed)$"),
    category_id: Optional[UUID] = Query(None),
    tag_ids: Optional[str] = Query(None, description="Comma-separated tag IDs"),
    search: Optional[str] = Query(None),
    sort_by: Optional[str] = Query(None, pattern="^(created_at|priority|due_date)$"),
    sort_order: str = Query("desc", pattern="^(asc|desc)$"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get all tasks with filters"""
    tag_id_list = None
    if tag_ids:
        try:
            tag_id_list = [UUID(tid.strip()) for tid in tag_ids.split(",")]
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid tag IDs format"
            )
    
    tasks = TaskRepository.get_all(
        db=db,
        user_id=current_user.id,
        status=status,
        category_id=category_id,
        tag_ids=tag_id_list,
        search=search,
        sort_by=sort_by,
        sort_order=sort_order
    )
    return tasks

@router.get("/todo", response_model=List[TaskResponse])
def get_todo_tasks(
    status: Optional[str] = Query(None, pattern="^(pending|in_progress|completed)$"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get tasks assigned to current user (TODO list)"""
    # Get only tasks assigned to current user
    query = db.query(TaskModel).options(
        joinedload(TaskModel.category),
        joinedload(TaskModel.tags),
        joinedload(TaskModel.owner),
        joinedload(TaskModel.assigned_to_user),
        joinedload(TaskModel.subtasks)
    ).filter(
        TaskModel.assigned_to_id == current_user.id
    )
    
    # Filter by status if provided
    if status:
        query = query.filter(TaskModel.status == status)
    
    # Order by created_at desc
    tasks = query.order_by(TaskModel.created_at.desc()).all()
    return tasks

@router.get("/stats/summary")
def get_stats(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get task statistics"""
    return TaskRepository.get_stats(db, current_user.id)

@router.get("/{task_id}", response_model=TaskResponse)
def get_task(
    task_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get task by ID"""
    from app.core.permissions import can_manage_task
    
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
    if not can_manage_task(current_user, task.user_id, task.assigned_to_id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="No access to this task"
        )
    
    return task

@router.post("", response_model=TaskResponse, status_code=status.HTTP_201_CREATED)
def create_task(
    task_data: TaskCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Create new task"""
    from app.repositories.user_repository import UserRepository
    
    # Verify category if provided
    if task_data.category_id:
        category = CategoryRepository.get_by_id(db, task_data.category_id, current_user.id)
        if not category:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Category not found"
            )
    
    # Resolve assigned_to_id from email if provided
    assigned_to_id = task_data.assigned_to_id
    if task_data.assigned_to_email and not assigned_to_id:
        assigned_user = UserRepository.get_by_email(db, task_data.assigned_to_email)
        if not assigned_user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"User with email {task_data.assigned_to_email} not found"
            )
        assigned_to_id = assigned_user.id
    
    task = TaskRepository.create(
        db=db,
        user_id=current_user.id,
        title=task_data.title,
        description=task_data.description,
        status=task_data.status,
        priority=task_data.priority,
        due_date=task_data.due_date,
        category_id=task_data.category_id,
        tag_ids=task_data.tag_ids,
        assigned_to_id=assigned_to_id,
        project_id=task_data.project_id,
        parent_task_id=task_data.parent_task_id
    )
    
    # Reload task with all relationships for proper serialization
    task = db.query(TaskModel).options(
        joinedload(TaskModel.category),
        joinedload(TaskModel.tags),
        joinedload(TaskModel.owner),
        joinedload(TaskModel.assigned_to_user),
        joinedload(TaskModel.subtasks)
    ).filter(TaskModel.id == task.id).first()
    
    return task

@router.put("/{task_id}", response_model=TaskResponse)
def update_task(
    task_id: UUID,
    task_update: TaskUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Update task"""
    from app.repositories.user_repository import UserRepository
    
    task = TaskRepository.get_by_id(db, task_id, current_user.id)
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found"
        )
    
    # Verify category if provided
    if task_update.category_id:
        category = CategoryRepository.get_by_id(db, task_update.category_id, current_user.id)
        if not category:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Category not found"
            )
    
    # Resolve assigned_to_id from email if provided
    assigned_to_id = task_update.assigned_to_id
    if task_update.assigned_to_email is not None:
        if task_update.assigned_to_email == "":
            # Clear assignment
            assigned_to_id = None
        else:
            assigned_user = UserRepository.get_by_email(db, task_update.assigned_to_email)
            if not assigned_user:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail=f"User with email {task_update.assigned_to_email} not found"
                )
            assigned_to_id = assigned_user.id
    
    updated_task = TaskRepository.update(
        db=db,
        task=task,
        title=task_update.title,
        description=task_update.description,
        status=task_update.status,
        priority=task_update.priority,
        due_date=task_update.due_date,
        category_id=task_update.category_id,
        tag_ids=task_update.tag_ids,
        assigned_to_id=assigned_to_id,
        project_id=task_update.project_id,
        position=task_update.position
    )
    
    # Reload with relationships
    updated_task = db.query(TaskModel).options(
        joinedload(TaskModel.category),
        joinedload(TaskModel.tags),
        joinedload(TaskModel.owner),
        joinedload(TaskModel.assigned_to_user),
        joinedload(TaskModel.subtasks)
    ).filter(TaskModel.id == updated_task.id).first()
    
    return updated_task

@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task(
    task_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Delete task"""
    task = TaskRepository.get_by_id(db, task_id, current_user.id)
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found"
        )
    
    TaskRepository.delete(db, task)
    return None

