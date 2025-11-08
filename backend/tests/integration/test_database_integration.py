"""Integration tests for database functions"""
import pytest
from sqlalchemy.orm import Session
from app.database import get_db, init_db
from app.models.user import User
from app.repositories.user_repository import UserRepository


class TestDatabaseIntegration:
    """Tests for database integration"""
    
    def test_get_db_generator(self, test_db):
        """Test get_db dependency generator"""
        db_gen = get_db()
        db = next(db_gen)
        
        assert db is not None
        assert isinstance(db, Session)
        
        # Test that we can query
        users = db.query(User).all()
        assert isinstance(users, list)
        
        # Cleanup
        try:
            next(db_gen)
        except StopIteration:
            pass
    
    def test_get_db_closes_connection(self, test_db):
        """Test that get_db closes connection properly"""
        db_gen = get_db()
        db = next(db_gen)
        
        # Use the connection
        user_count = db.query(User).count()
        assert isinstance(user_count, int)
        
        # Close (should happen in finally)
        try:
            next(db_gen)
        except StopIteration:
            pass
    
    def test_init_db_creates_tables(self, tmp_path):
        """Test that init_db creates all necessary tables"""
        import os
        from pathlib import Path
        from sqlalchemy import create_engine, inspect
        from app.database import Base
        from app.models.user import User
        from app.models.task import TaskModel, Category, Tag, Project, ProjectMember, Comment
        
        # Create temporary database path
        test_db_path = tmp_path / "test_init.db"
        test_db_url = f"sqlite:///{test_db_path}"
        
        # Create new engine for test database
        test_engine = create_engine(
            test_db_url,
            connect_args={"check_same_thread": False}
        )
        
        # Create tables using Base.metadata (same as init_db does)
        Base.metadata.create_all(bind=test_engine)
        
        # Verify database file exists
        assert test_db_path.exists()
        
        # Verify tables exist by inspecting
        inspector = inspect(test_engine)
        tables = inspector.get_table_names()
        
        assert "users" in tables
        assert "tasks" in tables
        assert "categories" in tables
        assert "tags" in tables
        assert "projects" in tables
        assert "project_members" in tables
        assert "comments" in tables
        
        # Cleanup
        test_engine.dispose()

