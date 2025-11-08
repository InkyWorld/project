"""Tag repository"""
from sqlalchemy.orm import Session
from uuid import UUID
from typing import List, Optional
from app.models.task import Tag

class TagRepository:
    """Repository for tag operations"""
    
    @staticmethod
    def get_all(db: Session, user_id: UUID) -> List[Tag]:
        """Get all tags for user"""
        return db.query(Tag).filter(Tag.user_id == user_id).all()
    
    @staticmethod
    def get_by_id(db: Session, tag_id: UUID, user_id: UUID) -> Optional[Tag]:
        """Get tag by ID"""
        return db.query(Tag).filter(
            Tag.id == tag_id,
            Tag.user_id == user_id
        ).first()
    
    @staticmethod
    def get_or_create(db: Session, user_id: UUID, name: str) -> Tag:
        """Get existing tag or create new one"""
        tag = db.query(Tag).filter(
            Tag.name == name,
            Tag.user_id == user_id
        ).first()
        
        if not tag:
            tag = Tag(user_id=user_id, name=name)
            db.add(tag)
            db.commit()
            db.refresh(tag)
        
        return tag
    
    @staticmethod
    def delete(db: Session, tag: Tag) -> None:
        """Delete tag"""
        db.delete(tag)
        db.commit()

