"""Category repository"""
from sqlalchemy.orm import Session
from uuid import UUID
from typing import List, Optional
from app.models.task import Category

class CategoryRepository:
    """Repository for category operations"""
    
    @staticmethod
    def get_all(db: Session, user_id: UUID) -> List[Category]:
        """Get all categories for user"""
        return db.query(Category).filter(Category.user_id == user_id).all()
    
    @staticmethod
    def get_by_id(db: Session, category_id: UUID, user_id: UUID) -> Optional[Category]:
        """Get category by ID"""
        return db.query(Category).filter(
            Category.id == category_id,
            Category.user_id == user_id
        ).first()
    
    @staticmethod
    def create(db: Session, user_id: UUID, name: str, color: str = "#4f46e5") -> Category:
        """Create new category"""
        category = Category(
            user_id=user_id,
            name=name,
            color=color
        )
        db.add(category)
        db.commit()
        db.refresh(category)
        return category
    
    @staticmethod
    def delete(db: Session, category: Category) -> None:
        """Delete category"""
        db.delete(category)
        db.commit()

