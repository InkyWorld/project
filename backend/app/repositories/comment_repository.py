"""Comment repository"""
from sqlalchemy.orm import Session
from uuid import UUID
from typing import List, Optional
from app.models.task import Comment

class CommentRepository:
    """Repository for comment operations"""
    
    @staticmethod
    def get_by_task(db: Session, task_id: UUID) -> List[Comment]:
        """Get all comments for a task"""
        return db.query(Comment).filter(Comment.task_id == task_id).order_by(Comment.created_at).all()
    
    @staticmethod
    def get_by_id(db: Session, comment_id: UUID) -> Optional[Comment]:
        """Get comment by ID"""
        return db.query(Comment).filter(Comment.id == comment_id).first()
    
    @staticmethod
    def create(db: Session, task_id: UUID, user_id: UUID, content: str) -> Comment:
        """Create new comment"""
        comment = Comment(
            task_id=task_id,
            user_id=user_id,
            content=content
        )
        db.add(comment)
        db.commit()
        db.refresh(comment)
        return comment
    
    @staticmethod
    def update(db: Session, comment: Comment, content: str) -> Comment:
        """Update comment"""
        comment.content = content
        db.commit()
        db.refresh(comment)
        return comment
    
    @staticmethod
    def delete(db: Session, comment: Comment) -> None:
        """Delete comment"""
        db.delete(comment)
        db.commit()

