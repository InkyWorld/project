"""Task repository"""
from sqlalchemy.orm import Session
from sqlalchemy import or_, func
from sqlalchemy.orm import joinedload
from uuid import UUID
from typing import Optional, List
from datetime import datetime
from app.models.task import TaskModel, Category, Tag
from app.models.user import User

class TaskRepository:
    """Repository for task operations"""
    
    @staticmethod
    def get_by_id(db: Session, task_id: UUID, user_id: UUID) -> Optional[TaskModel]:
        """Get task by ID for specific user (owner or assigned)"""
        return db.query(TaskModel).filter(
            TaskModel.id == task_id,
            or_(
                TaskModel.user_id == user_id,
                TaskModel.assigned_to_id == user_id
            )
        ).options(
            joinedload(TaskModel.category),
            joinedload(TaskModel.tags),
            joinedload(TaskModel.owner),
            joinedload(TaskModel.assigned_to_user),
            joinedload(TaskModel.subtasks)
        ).first()
    
    @staticmethod
    def get_all(
        db: Session,
        user_id: UUID,
        status: Optional[str] = None,
        category_id: Optional[UUID] = None,
        tag_ids: Optional[List[UUID]] = None,
        search: Optional[str] = None,
        sort_by: Optional[str] = None,
        sort_order: str = "desc"
    ) -> List[TaskModel]:
        """Get all tasks with filters (own tasks and assigned tasks)"""
        query = db.query(TaskModel).filter(
            or_(
                TaskModel.user_id == user_id,
                TaskModel.assigned_to_id == user_id
            )
        )
        
        # Status filter
        if status:
            query = query.filter(TaskModel.status == status)
        
        # Category filter
        if category_id:
            query = query.filter(TaskModel.category_id == category_id)
        
        # Tag filter
        if tag_ids:
            query = query.filter(TaskModel.tags.any(Tag.id.in_(tag_ids)))
        
        # Search filter
        if search:
            search_term = f"%{search}%"
            query = query.filter(
                or_(
                    TaskModel.title.ilike(search_term),
                    TaskModel.description.ilike(search_term)
                )
            )
        
        # Sorting
        if sort_by == "priority":
            order_by = TaskModel.priority.desc() if sort_order == "desc" else TaskModel.priority.asc()
        elif sort_by == "due_date":
            order_by = TaskModel.due_date.desc() if sort_order == "desc" else TaskModel.due_date.asc()
        elif sort_by == "position":
            order_by = TaskModel.position.asc()
        else:  # created_at by default
            order_by = TaskModel.created_at.desc() if sort_order == "desc" else TaskModel.created_at.asc()
        
        # Eager load relationships
        query = query.options(
            joinedload(TaskModel.category),
            joinedload(TaskModel.tags),
            joinedload(TaskModel.owner),
            joinedload(TaskModel.assigned_to_user),
            joinedload(TaskModel.subtasks)
        )
        
        query = query.order_by(order_by)
        return query.all()
    
    @staticmethod
    def create(
        db: Session,
        user_id: UUID,
        title: str,
        description: Optional[str],
        status: str,
        priority: str,
        due_date: Optional[datetime],
        category_id: Optional[UUID],
        tag_ids: Optional[List[UUID]],
        assigned_to_id: Optional[UUID] = None,
        project_id: Optional[UUID] = None,
        parent_task_id: Optional[UUID] = None
    ) -> TaskModel:
        """Create new task"""
        task = TaskModel(
            user_id=user_id,
            title=title,
            description=description,
            status=status,
            priority=priority,
            due_date=due_date,
            category_id=category_id,
            assigned_to_id=assigned_to_id,
            project_id=project_id,
            parent_task_id=parent_task_id
        )
        
        if tag_ids:
            tags = db.query(Tag).filter(Tag.id.in_(tag_ids), Tag.user_id == user_id).all()
            task.tags = tags
        
        db.add(task)
        db.commit()
        db.refresh(task)
        return task
    
    @staticmethod
    def update(
        db: Session,
        task: TaskModel,
        title: Optional[str] = None,
        description: Optional[str] = None,
        status: Optional[str] = None,
        priority: Optional[str] = None,
        due_date: Optional[datetime] = None,
        category_id: Optional[UUID] = None,
        tag_ids: Optional[List[UUID]] = None,
        assigned_to_id: Optional[UUID] = None,
        project_id: Optional[UUID] = None,
        position: Optional[int] = None
    ) -> TaskModel:
        """Update task"""
        if title is not None:
            task.title = title
        if description is not None:
            task.description = description
        if status is not None:
            task.status = status
        if priority is not None:
            task.priority = priority
        if due_date is not None:
            task.due_date = due_date
        if category_id is not None:
            task.category_id = category_id
        if tag_ids is not None:
            tags = db.query(Tag).filter(Tag.id.in_(tag_ids), Tag.user_id == task.user_id).all()
            task.tags = tags
        if assigned_to_id is not None:
            task.assigned_to_id = assigned_to_id
        if project_id is not None:
            task.project_id = project_id
        if position is not None:
            task.position = position
        
        task.updated_at = datetime.now()
        db.commit()
        db.refresh(task)
        return task
    
    @staticmethod
    def delete(db: Session, task: TaskModel) -> None:
        """Delete task"""
        db.delete(task)
        db.commit()
    
    @staticmethod
    def get_stats(db: Session, user_id: UUID) -> dict:
        """Get statistics for user's tasks"""
        total = db.query(TaskModel).filter(TaskModel.user_id == user_id).count()
        
        by_status = {
            "pending": db.query(TaskModel).filter(
                TaskModel.user_id == user_id,
                TaskModel.status == "pending"
            ).count(),
            "in_progress": db.query(TaskModel).filter(
                TaskModel.user_id == user_id,
                TaskModel.status == "in_progress"
            ).count(),
            "completed": db.query(TaskModel).filter(
                TaskModel.user_id == user_id,
                TaskModel.status == "completed"
            ).count()
        }
        
        by_priority = {
            "low": db.query(TaskModel).filter(
                TaskModel.user_id == user_id,
                TaskModel.priority == "low"
            ).count(),
            "medium": db.query(TaskModel).filter(
                TaskModel.user_id == user_id,
                TaskModel.priority == "medium"
            ).count(),
            "high": db.query(TaskModel).filter(
                TaskModel.user_id == user_id,
                TaskModel.priority == "high"
            ).count()
        }
        
        overdue = db.query(TaskModel).filter(
            TaskModel.user_id == user_id,
            TaskModel.due_date < datetime.now(),
            TaskModel.status != "completed"
        ).count()
        
        return {
            "total": total,
            "by_status": by_status,
            "by_priority": by_priority,
            "overdue": overdue
        }

