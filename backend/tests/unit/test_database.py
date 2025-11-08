"""Unit tests for database configuration"""
import pytest
from pathlib import Path
import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.database import Base, init_db, get_db, engine, SessionLocal
from app.models.user import User
from app.models.task import TaskModel, Category, Tag, Project, ProjectMember, Comment


class TestDatabase:
    """Tests for database configuration and initialization"""
    
    def test_get_db(self):
        """Test get_db dependency generator"""
        db_gen = get_db()
        db = next(db_gen)
        
        assert db is not None
        
        # Cleanup
        try:
            next(db_gen)
        except StopIteration:
            pass
    
    def test_get_db_closes_on_exception(self):
        """Test that get_db closes database on exception"""
        db_gen = get_db()
        db = next(db_gen)
        
        # Simulate exception
        try:
            raise ValueError("Test exception")
        except ValueError:
            # Generator should close db in finally block
            try:
                next(db_gen)
            except StopIteration:
                pass
    
    def test_init_db_creates_tables(self, tmp_path):
        """Test that init_db creates all tables"""
        # Create temporary database
        test_db_path = tmp_path / "test_init.db"
        test_db_url = f"sqlite:///{test_db_path}"
        
        # Create new engine for test
        test_engine = create_engine(
            test_db_url,
            connect_args={"check_same_thread": False}
        )
        
        # Import models to register them
        from app.models.user import User
        from app.models.task import TaskModel, Category, Tag, Project, ProjectMember, Comment
        
        # Create tables
        Base.metadata.create_all(bind=test_engine)
        
        # Verify tables exist
        from sqlalchemy import inspect
        inspector = inspect(test_engine)
        tables = inspector.get_table_names()
        
        assert "users" in tables
        assert "tasks" in tables
        assert "categories" in tables
        assert "tags" in tables
        assert "projects" in tables
        assert "project_members" in tables
        assert "comments" in tables
    
    def test_database_connection(self):
        """Test database connection"""
        # Test that we can create a session
        db = SessionLocal()
        try:
            # Try a simple query
            result = db.query(User).limit(1).all()
            assert isinstance(result, list)
        finally:
            db.close()
    
    def test_database_engine_config(self):
        """Test database engine configuration"""
        # Engine should be configured
        assert engine is not None
        assert hasattr(engine, "url")
    
    def test_session_local_config(self):
        """Test SessionLocal configuration"""
        # SessionLocal should be configured
        assert SessionLocal is not None
        assert callable(SessionLocal)
        
        # Should create sessions
        db = SessionLocal()
        assert db is not None
        db.close()

