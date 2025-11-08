"""User repository"""
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from uuid import UUID
from app.models.user import User
from app.core.security import get_password_hash
from typing import Optional

class UserRepository:
    """Repository for user operations"""
    
    @staticmethod
    def get_by_username(db: Session, username: str) -> Optional[User]:
        """Get user by username"""
        return db.query(User).filter(User.username == username).first()
    
    @staticmethod
    def get_by_email(db: Session, email: str) -> Optional[User]:
        """Get user by email"""
        return db.query(User).filter(User.email == email).first()
    
    @staticmethod
    def get_by_id(db: Session, user_id: UUID) -> Optional[User]:
        """Get user by ID"""
        return db.query(User).filter(User.id == user_id).first()
    
    @staticmethod
    def create(db: Session, username: str, email: str, password: str, full_name: Optional[str] = None) -> User:
        """Create new user"""
        try:
            # Hash password before creating user
            hashed_password = get_password_hash(password)
            
            user = User(
                username=username,
                email=email,
                hashed_password=hashed_password,
                full_name=full_name
            )
            db.add(user)
            db.commit()
            db.refresh(user)
            return user
        except ValueError as e:
            db.rollback()
            raise e
        except IntegrityError:
            db.rollback()
            raise ValueError("Username or email already exists")
        except Exception as e:
            db.rollback()
            error_msg = str(e)
            raise ValueError(f"Error creating user: {error_msg}")
    
    @staticmethod
    def is_active(db: Session, user: User) -> bool:
        """Check if user is active"""
        return user.is_active if user else False
    
    @staticmethod
    def authenticate(db: Session, username: str, password: str) -> Optional[User]:
        """Authenticate user by username and password"""
        from app.core.security import verify_password
        
        user = UserRepository.get_by_username(db, username)
        if not user:
            return None
        
        if not verify_password(password, user.hashed_password):
            return None
        
        if not user.is_active:
            return None
        
        return user

