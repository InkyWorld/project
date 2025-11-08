"""Extended unit tests for repositories"""
import pytest
from uuid import uuid4
from app.repositories.category_repository import CategoryRepository
from app.repositories.tag_repository import TagRepository
from app.repositories.comment_repository import CommentRepository
from app.repositories.user_repository import UserRepository
from app.repositories.task_repository import TaskRepository
from app.models.user import User
from app.models.task import TaskModel


class TestCategoryRepository:
    """Tests for CategoryRepository"""
    
    def test_get_all_categories(self, test_db):
        """Test getting all categories for user"""
        user = UserRepository.create(
            db=test_db,
            username="catuser",
            email="cat@example.com",
            password="password123"
        )
        
        # Create categories
        cat1 = CategoryRepository.create(test_db, user.id, "Work", "#FF0000")
        cat2 = CategoryRepository.create(test_db, user.id, "Personal", "#00FF00")
        
        categories = CategoryRepository.get_all(test_db, user.id)
        assert len(categories) == 2
        assert cat1.id in [c.id for c in categories]
        assert cat2.id in [c.id for c in categories]
    
    def test_get_category_by_id(self, test_db):
        """Test getting category by ID"""
        user = UserRepository.create(
            db=test_db,
            username="catuser2",
            email="cat2@example.com",
            password="password123"
        )
        
        category = CategoryRepository.create(test_db, user.id, "Test", "#0000FF")
        
        found = CategoryRepository.get_by_id(test_db, category.id, user.id)
        assert found is not None
        assert found.id == category.id
        assert found.name == "Test"
    
    def test_get_category_by_id_wrong_user(self, test_db):
        """Test getting category by ID for different user"""
        user1 = UserRepository.create(
            db=test_db,
            username="user1",
            email="user1@example.com",
            password="password123"
        )
        user2 = UserRepository.create(
            db=test_db,
            username="user2",
            email="user2@example.com",
            password="password123"
        )
        
        category = CategoryRepository.create(test_db, user1.id, "Private", "#FF00FF")
        
        # User2 should not see user1's category
        found = CategoryRepository.get_by_id(test_db, category.id, user2.id)
        assert found is None
    
    def test_create_category(self, test_db):
        """Test creating category"""
        user = UserRepository.create(
            db=test_db,
            username="catuser3",
            email="cat3@example.com",
            password="password123"
        )
        
        category = CategoryRepository.create(test_db, user.id, "New Category", "#FFFF00")
        
        assert category.id is not None
        assert category.name == "New Category"
        assert category.color == "#FFFF00"
        assert category.user_id == user.id
    
    def test_create_category_default_color(self, test_db):
        """Test creating category with default color"""
        user = UserRepository.create(
            db=test_db,
            username="catuser4",
            email="cat4@example.com",
            password="password123"
        )
        
        category = CategoryRepository.create(test_db, user.id, "Default Color")
        
        assert category.color == "#4f46e5"  # Default color
    
    def test_delete_category(self, test_db):
        """Test deleting category"""
        user = UserRepository.create(
            db=test_db,
            username="catuser5",
            email="cat5@example.com",
            password="password123"
        )
        
        category = CategoryRepository.create(test_db, user.id, "To Delete", "#FF0000")
        category_id = category.id
        
        CategoryRepository.delete(test_db, category)
        
        found = CategoryRepository.get_by_id(test_db, category_id, user.id)
        assert found is None


class TestTagRepository:
    """Tests for TagRepository"""
    
    def test_get_all_tags(self, test_db):
        """Test getting all tags for user"""
        user = UserRepository.create(
            db=test_db,
            username="taguser",
            email="tag@example.com",
            password="password123"
        )
        
        tag1 = TagRepository.get_or_create(test_db, user.id, "urgent")
        tag2 = TagRepository.get_or_create(test_db, user.id, "important")
        
        tags = TagRepository.get_all(test_db, user.id)
        assert len(tags) == 2
        assert tag1.id in [t.id for t in tags]
        assert tag2.id in [t.id for t in tags]
    
    def test_get_tag_by_id(self, test_db):
        """Test getting tag by ID"""
        user = UserRepository.create(
            db=test_db,
            username="taguser2",
            email="tag2@example.com",
            password="password123"
        )
        
        tag = TagRepository.get_or_create(test_db, user.id, "bug")
        
        found = TagRepository.get_by_id(test_db, tag.id, user.id)
        assert found is not None
        assert found.id == tag.id
        assert found.name == "bug"
    
    def test_get_tag_by_id_wrong_user(self, test_db):
        """Test getting tag by ID for different user"""
        user1 = UserRepository.create(
            db=test_db,
            username="user3",
            email="user3@example.com",
            password="password123"
        )
        user2 = UserRepository.create(
            db=test_db,
            username="user4",
            email="user4@example.com",
            password="password123"
        )
        
        tag = TagRepository.get_or_create(test_db, user1.id, "private")
        
        # User2 should not see user1's tag
        found = TagRepository.get_by_id(test_db, tag.id, user2.id)
        assert found is None
    
    def test_get_or_create_new_tag(self, test_db):
        """Test get_or_create with new tag"""
        user = UserRepository.create(
            db=test_db,
            username="taguser3",
            email="tag3@example.com",
            password="password123"
        )
        
        tag = TagRepository.get_or_create(test_db, user.id, "newtag")
        
        assert tag.id is not None
        assert tag.name == "newtag"
        assert tag.user_id == user.id
    
    def test_get_or_create_existing_tag(self, test_db):
        """Test get_or_create with existing tag"""
        user = UserRepository.create(
            db=test_db,
            username="taguser4",
            email="tag4@example.com",
            password="password123"
        )
        
        tag1 = TagRepository.get_or_create(test_db, user.id, "existing")
        tag2 = TagRepository.get_or_create(test_db, user.id, "existing")
        
        # Should return same tag
        assert tag1.id == tag2.id
        assert tag1.name == tag2.name
    
    def test_delete_tag(self, test_db):
        """Test deleting tag"""
        user = UserRepository.create(
            db=test_db,
            username="taguser5",
            email="tag5@example.com",
            password="password123"
        )
        
        tag = TagRepository.get_or_create(test_db, user.id, "to-delete")
        tag_id = tag.id
        
        TagRepository.delete(test_db, tag)
        
        found = TagRepository.get_by_id(test_db, tag_id, user.id)
        assert found is None


class TestCommentRepository:
    """Tests for CommentRepository"""
    
    def test_get_comments_by_task(self, test_db):
        """Test getting comments for a task"""
        user = UserRepository.create(
            db=test_db,
            username="commentuser",
            email="comment@example.com",
            password="password123"
        )
        
        task = TaskRepository.create(
            db=test_db,
            user_id=user.id,
            title="Task",
            description=None,
            status="pending",
            priority="medium",
            due_date=None,
            category_id=None,
            tag_ids=None
        )
        
        comment1 = CommentRepository.create(test_db, task.id, user.id, "First comment")
        comment2 = CommentRepository.create(test_db, task.id, user.id, "Second comment")
        
        comments = CommentRepository.get_by_task(test_db, task.id)
        assert len(comments) == 2
        assert comment1.id in [c.id for c in comments]
        assert comment2.id in [c.id for c in comments]
    
    def test_get_comment_by_id(self, test_db):
        """Test getting comment by ID"""
        user = UserRepository.create(
            db=test_db,
            username="commentuser2",
            email="comment2@example.com",
            password="password123"
        )
        
        task = TaskRepository.create(
            db=test_db,
            user_id=user.id,
            title="Task",
            description=None,
            status="pending",
            priority="medium",
            due_date=None,
            category_id=None,
            tag_ids=None
        )
        
        comment = CommentRepository.create(test_db, task.id, user.id, "Test comment")
        
        found = CommentRepository.get_by_id(test_db, comment.id)
        assert found is not None
        assert found.id == comment.id
        assert found.content == "Test comment"
    
    def test_get_comment_by_id_not_found(self, test_db):
        """Test getting non-existent comment"""
        fake_id = uuid4()
        found = CommentRepository.get_by_id(test_db, fake_id)
        assert found is None
    
    def test_create_comment(self, test_db):
        """Test creating comment"""
        user = UserRepository.create(
            db=test_db,
            username="commentuser3",
            email="comment3@example.com",
            password="password123"
        )
        
        task = TaskRepository.create(
            db=test_db,
            user_id=user.id,
            title="Task",
            description=None,
            status="pending",
            priority="medium",
            due_date=None,
            category_id=None,
            tag_ids=None
        )
        
        comment = CommentRepository.create(test_db, task.id, user.id, "New comment")
        
        assert comment.id is not None
        assert comment.content == "New comment"
        assert comment.task_id == task.id
        assert comment.user_id == user.id
    
    def test_update_comment(self, test_db):
        """Test updating comment"""
        user = UserRepository.create(
            db=test_db,
            username="commentuser4",
            email="comment4@example.com",
            password="password123"
        )
        
        task = TaskRepository.create(
            db=test_db,
            user_id=user.id,
            title="Task",
            description=None,
            status="pending",
            priority="medium",
            due_date=None,
            category_id=None,
            tag_ids=None
        )
        
        comment = CommentRepository.create(test_db, task.id, user.id, "Original")
        
        updated = CommentRepository.update(test_db, comment, "Updated")
        
        assert updated.content == "Updated"
        assert updated.id == comment.id
    
    def test_delete_comment(self, test_db):
        """Test deleting comment"""
        user = UserRepository.create(
            db=test_db,
            username="commentuser5",
            email="comment5@example.com",
            password="password123"
        )
        
        task = TaskRepository.create(
            db=test_db,
            user_id=user.id,
            title="Task",
            description=None,
            status="pending",
            priority="medium",
            due_date=None,
            category_id=None,
            tag_ids=None
        )
        
        comment = CommentRepository.create(test_db, task.id, user.id, "To delete")
        comment_id = comment.id
        
        CommentRepository.delete(test_db, comment)
        
        found = CommentRepository.get_by_id(test_db, comment_id)
        assert found is None

