"""Integration tests for comments API endpoints"""
import pytest
from fastapi.testclient import TestClient
from uuid import uuid4


class TestCommentsAPI:
    """Integration tests for comments endpoints"""
    
    def test_get_task_comments(self, client, test_db):
        """Test getting comments for a task"""
        # Register and login
        client.post("/api/auth/register", json={
            "username": "commentuser",
            "email": "comment@example.com",
            "password": "password123"
        })
        login_response = client.post("/api/auth/login", json={
            "username": "commentuser",
            "password": "password123"
        })
        token = login_response.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}
        
        # Create a task
        task_response = client.post("/api/tasks", json={
            "title": "Test Task",
            "description": "Test description",
            "status": "pending"
        }, headers=headers)
        task_id = task_response.json()["id"]
        
        # Create a comment
        client.post(f"/api/comments/task/{task_id}", json={
            "content": "Test comment"
        }, headers=headers)
        
        # Get comments
        response = client.get(f"/api/comments/task/{task_id}", headers=headers)
        assert response.status_code == 200
        comments = response.json()
        assert len(comments) == 1
        assert comments[0]["content"] == "Test comment"
    
    def test_get_comments_task_not_found(self, client, test_db):
        """Test getting comments for non-existent task"""
        # Register and login
        client.post("/api/auth/register", json={
            "username": "commentuser2",
            "email": "comment2@example.com",
            "password": "password123"
        })
        login_response = client.post("/api/auth/login", json={
            "username": "commentuser2",
            "password": "password123"
        })
        token = login_response.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}
        
        # Try to get comments for non-existent task
        fake_task_id = uuid4()
        response = client.get(f"/api/comments/task/{fake_task_id}", headers=headers)
        assert response.status_code == 404
    
    def test_get_comments_unauthorized_access(self, client, test_db):
        """Test getting comments for task user doesn't have access to"""
        # Create first user and task
        client.post("/api/auth/register", json={
            "username": "user1",
            "email": "user1@example.com",
            "password": "password123"
        })
        login1 = client.post("/api/auth/login", json={
            "username": "user1",
            "password": "password123"
        })
        token1 = login1.json()["access_token"]
        headers1 = {"Authorization": f"Bearer {token1}"}
        
        task_response = client.post("/api/tasks", json={
            "title": "Private Task",
            "status": "pending"
        }, headers=headers1)
        task_id = task_response.json()["id"]
        
        # Create second user
        client.post("/api/auth/register", json={
            "username": "user2",
            "email": "user2@example.com",
            "password": "password123"
        })
        login2 = client.post("/api/auth/login", json={
            "username": "user2",
            "password": "password123"
        })
        token2 = login2.json()["access_token"]
        headers2 = {"Authorization": f"Bearer {token2}"}
        
        # Try to get comments for task owned by user1
        response = client.get(f"/api/comments/task/{task_id}", headers=headers2)
        assert response.status_code == 403
    
    def test_create_comment(self, client, test_db):
        """Test creating a comment"""
        # Register and login
        client.post("/api/auth/register", json={
            "username": "commentuser3",
            "email": "comment3@example.com",
            "password": "password123"
        })
        login_response = client.post("/api/auth/login", json={
            "username": "commentuser3",
            "password": "password123"
        })
        token = login_response.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}
        
        # Create a task
        task_response = client.post("/api/tasks", json={
            "title": "Test Task",
            "status": "pending"
        }, headers=headers)
        task_id = task_response.json()["id"]
        
        # Create a comment
        response = client.post(f"/api/comments/task/{task_id}", json={
            "content": "New comment"
        }, headers=headers)
        assert response.status_code == 201
        comment = response.json()
        assert comment["content"] == "New comment"
        assert "id" in comment
        assert "created_at" in comment
    
    def test_create_comment_task_not_found(self, client, test_db):
        """Test creating comment for non-existent task"""
        # Register and login
        client.post("/api/auth/register", json={
            "username": "commentuser4",
            "email": "comment4@example.com",
            "password": "password123"
        })
        login_response = client.post("/api/auth/login", json={
            "username": "commentuser4",
            "password": "password123"
        })
        token = login_response.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}
        
        # Try to create comment for non-existent task
        fake_task_id = uuid4()
        response = client.post(f"/api/comments/task/{fake_task_id}", json={
            "content": "Comment"
        }, headers=headers)
        assert response.status_code == 404
    
    def test_update_comment(self, client, test_db):
        """Test updating a comment"""
        # Register and login
        client.post("/api/auth/register", json={
            "username": "commentuser5",
            "email": "comment5@example.com",
            "password": "password123"
        })
        login_response = client.post("/api/auth/login", json={
            "username": "commentuser5",
            "password": "password123"
        })
        token = login_response.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}
        
        # Create a task and comment
        task_response = client.post("/api/tasks", json={
            "title": "Test Task",
            "status": "pending"
        }, headers=headers)
        task_id = task_response.json()["id"]
        
        comment_response = client.post(f"/api/comments/task/{task_id}", json={
            "content": "Original comment"
        }, headers=headers)
        comment_id = comment_response.json()["id"]
        
        # Update comment
        response = client.put(f"/api/comments/{comment_id}", json={
            "content": "Updated comment"
        }, headers=headers)
        assert response.status_code == 200
        assert response.json()["content"] == "Updated comment"
    
    def test_update_comment_not_found(self, client, test_db):
        """Test updating non-existent comment"""
        # Register and login
        client.post("/api/auth/register", json={
            "username": "commentuser6",
            "email": "comment6@example.com",
            "password": "password123"
        })
        login_response = client.post("/api/auth/login", json={
            "username": "commentuser6",
            "password": "password123"
        })
        token = login_response.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}
        
        # Try to update non-existent comment
        fake_comment_id = uuid4()
        response = client.put(f"/api/comments/{fake_comment_id}", json={
            "content": "Updated"
        }, headers=headers)
        assert response.status_code == 404
    
    def test_update_comment_unauthorized(self, client, test_db):
        """Test updating comment by another user"""
        # Create first user and comment
        client.post("/api/auth/register", json={
            "username": "user3",
            "email": "user3@example.com",
            "password": "password123"
        })
        login1 = client.post("/api/auth/login", json={
            "username": "user3",
            "password": "password123"
        })
        token1 = login1.json()["access_token"]
        headers1 = {"Authorization": f"Bearer {token1}"}
        
        task_response = client.post("/api/tasks", json={
            "title": "Task",
            "status": "pending"
        }, headers=headers1)
        task_id = task_response.json()["id"]
        
        comment_response = client.post(f"/api/comments/task/{task_id}", json={
            "content": "Comment"
        }, headers=headers1)
        comment_id = comment_response.json()["id"]
        
        # Create second user
        client.post("/api/auth/register", json={
            "username": "user4",
            "email": "user4@example.com",
            "password": "password123"
        })
        login2 = client.post("/api/auth/login", json={
            "username": "user4",
            "password": "password123"
        })
        token2 = login2.json()["access_token"]
        headers2 = {"Authorization": f"Bearer {token2}"}
        
        # Try to update comment by user1
        response = client.put(f"/api/comments/{comment_id}", json={
            "content": "Hacked"
        }, headers=headers2)
        assert response.status_code == 403
    
    def test_delete_comment(self, client, test_db):
        """Test deleting a comment"""
        # Register and login
        client.post("/api/auth/register", json={
            "username": "commentuser7",
            "email": "comment7@example.com",
            "password": "password123"
        })
        login_response = client.post("/api/auth/login", json={
            "username": "commentuser7",
            "password": "password123"
        })
        token = login_response.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}
        
        # Create a task and comment
        task_response = client.post("/api/tasks", json={
            "title": "Test Task",
            "status": "pending"
        }, headers=headers)
        task_id = task_response.json()["id"]
        
        comment_response = client.post(f"/api/comments/task/{task_id}", json={
            "content": "To be deleted"
        }, headers=headers)
        comment_id = comment_response.json()["id"]
        
        # Delete comment
        response = client.delete(f"/api/comments/{comment_id}", headers=headers)
        assert response.status_code == 204
        
        # Verify comment is deleted
        comments_response = client.get(f"/api/comments/task/{task_id}", headers=headers)
        comments = comments_response.json()
        assert len(comments) == 0
    
    def test_delete_comment_not_found(self, client, test_db):
        """Test deleting non-existent comment"""
        # Register and login
        client.post("/api/auth/register", json={
            "username": "commentuser8",
            "email": "comment8@example.com",
            "password": "password123"
        })
        login_response = client.post("/api/auth/login", json={
            "username": "commentuser8",
            "password": "password123"
        })
        token = login_response.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}
        
        # Try to delete non-existent comment
        fake_comment_id = uuid4()
        response = client.delete(f"/api/comments/{fake_comment_id}", headers=headers)
        assert response.status_code == 404
    
    def test_delete_comment_as_manager(self, client, test_db):
        """Test deleting comment as manager (should be allowed)"""
        # Create manager user
        from app.models.user import User
        from app.repositories.user_repository import UserRepository
        
        manager = UserRepository.create(
            test_db,
            username="manager",
            email="manager@example.com",
            password="password123",
            full_name="Manager"
        )
        manager.role = "manager"
        test_db.commit()
        
        # Create regular user and comment
        client.post("/api/auth/register", json={
            "username": "regular",
            "email": "regular@example.com",
            "password": "password123"
        })
        login1 = client.post("/api/auth/login", json={
            "username": "regular",
            "password": "password123"
        })
        token1 = login1.json()["access_token"]
        headers1 = {"Authorization": f"Bearer {token1}"}
        
        task_response = client.post("/api/tasks", json={
            "title": "Task",
            "status": "pending"
        }, headers=headers1)
        task_id = task_response.json()["id"]
        
        comment_response = client.post(f"/api/comments/task/{task_id}", json={
            "content": "Comment"
        }, headers=headers1)
        comment_id = comment_response.json()["id"]
        
        # Login as manager
        login2 = client.post("/api/auth/login", json={
            "username": "manager",
            "password": "password123"
        })
        token2 = login2.json()["access_token"]
        headers2 = {"Authorization": f"Bearer {token2}"}
        
        # Manager should be able to delete comment
        response = client.delete(f"/api/comments/{comment_id}", headers=headers2)
        assert response.status_code == 204

