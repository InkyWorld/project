"""Integration tests for tags API endpoints"""
import pytest
from fastapi.testclient import TestClient
from uuid import uuid4


class TestTagsAPI:
    """Integration tests for tags endpoints"""
    
    def test_get_tags(self, client, test_db):
        """Test getting all tags"""
        # Register and login
        client.post("/api/auth/register", json={
            "username": "taguser",
            "email": "tag@example.com",
            "password": "password123"
        })
        login_response = client.post("/api/auth/login", json={
            "username": "taguser",
            "password": "password123"
        })
        token = login_response.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}
        
        # Get tags (should be empty initially)
        response = client.get("/api/tags", headers=headers)
        assert response.status_code == 200
        assert isinstance(response.json(), list)
    
    def test_create_tag(self, client, test_db):
        """Test creating a tag"""
        # Register and login
        client.post("/api/auth/register", json={
            "username": "taguser2",
            "email": "tag2@example.com",
            "password": "password123"
        })
        login_response = client.post("/api/auth/login", json={
            "username": "taguser2",
            "password": "password123"
        })
        token = login_response.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}
        
        # Create tag
        response = client.post("/api/tags", json={
            "name": "urgent"
        }, headers=headers)
        assert response.status_code == 201
        tag = response.json()
        assert tag["name"] == "urgent"
        assert "id" in tag
    
    def test_create_duplicate_tag(self, client, test_db):
        """Test creating duplicate tag (should return existing)"""
        # Register and login
        client.post("/api/auth/register", json={
            "username": "taguser3",
            "email": "tag3@example.com",
            "password": "password123"
        })
        login_response = client.post("/api/auth/login", json={
            "username": "taguser3",
            "password": "password123"
        })
        token = login_response.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}
        
        # Create tag first time
        response1 = client.post("/api/tags", json={
            "name": "important"
        }, headers=headers)
        tag_id1 = response1.json()["id"]
        
        # Create same tag again
        response2 = client.post("/api/tags", json={
            "name": "important"
        }, headers=headers)
        tag_id2 = response2.json()["id"]
        
        # Should return same tag (get_or_create)
        assert tag_id1 == tag_id2
    
    def test_get_tag_by_id(self, client, test_db):
        """Test getting tag by ID"""
        # Register and login
        client.post("/api/auth/register", json={
            "username": "taguser4",
            "email": "tag4@example.com",
            "password": "password123"
        })
        login_response = client.post("/api/auth/login", json={
            "username": "taguser4",
            "password": "password123"
        })
        token = login_response.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}
        
        # Create tag
        create_response = client.post("/api/tags", json={
            "name": "bug"
        }, headers=headers)
        tag_id = create_response.json()["id"]
        
        # Get tag
        response = client.get(f"/api/tags/{tag_id}", headers=headers)
        assert response.status_code == 200
        tag = response.json()
        assert tag["name"] == "bug"
        assert tag["id"] == tag_id
    
    def test_get_tag_not_found(self, client, test_db):
        """Test getting non-existent tag"""
        # Register and login
        client.post("/api/auth/register", json={
            "username": "taguser5",
            "email": "tag5@example.com",
            "password": "password123"
        })
        login_response = client.post("/api/auth/login", json={
            "username": "taguser5",
            "password": "password123"
        })
        token = login_response.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}
        
        # Try to get non-existent tag
        fake_tag_id = uuid4()
        response = client.get(f"/api/tags/{fake_tag_id}", headers=headers)
        assert response.status_code == 404
    
    def test_get_tag_unauthorized(self, client, test_db):
        """Test getting tag from another user"""
        # Create first user and tag
        client.post("/api/auth/register", json={
            "username": "user7",
            "email": "user7@example.com",
            "password": "password123"
        })
        login1 = client.post("/api/auth/login", json={
            "username": "user7",
            "password": "password123"
        })
        token1 = login1.json()["access_token"]
        headers1 = {"Authorization": f"Bearer {token1}"}
        
        create_response = client.post("/api/tags", json={
            "name": "private"
        }, headers=headers1)
        tag_id = create_response.json()["id"]
        
        # Create second user
        client.post("/api/auth/register", json={
            "username": "user8",
            "email": "user8@example.com",
            "password": "password123"
        })
        login2 = client.post("/api/auth/login", json={
            "username": "user8",
            "password": "password123"
        })
        token2 = login2.json()["access_token"]
        headers2 = {"Authorization": f"Bearer {token2}"}
        
        # Try to get tag from user1
        response = client.get(f"/api/tags/{tag_id}", headers=headers2)
        assert response.status_code == 404
    
    def test_delete_tag(self, client, test_db):
        """Test deleting a tag"""
        # Register and login
        client.post("/api/auth/register", json={
            "username": "taguser6",
            "email": "tag6@example.com",
            "password": "password123"
        })
        login_response = client.post("/api/auth/login", json={
            "username": "taguser6",
            "password": "password123"
        })
        token = login_response.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}
        
        # Create tag
        create_response = client.post("/api/tags", json={
            "name": "to-delete"
        }, headers=headers)
        tag_id = create_response.json()["id"]
        
        # Delete tag
        response = client.delete(f"/api/tags/{tag_id}", headers=headers)
        assert response.status_code == 204
        
        # Verify tag is deleted
        get_response = client.get(f"/api/tags/{tag_id}", headers=headers)
        assert get_response.status_code == 404
    
    def test_delete_tag_not_found(self, client, test_db):
        """Test deleting non-existent tag"""
        # Register and login
        client.post("/api/auth/register", json={
            "username": "taguser7",
            "email": "tag7@example.com",
            "password": "password123"
        })
        login_response = client.post("/api/auth/login", json={
            "username": "taguser7",
            "password": "password123"
        })
        token = login_response.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}
        
        # Try to delete non-existent tag
        fake_tag_id = uuid4()
        response = client.delete(f"/api/tags/{fake_tag_id}", headers=headers)
        assert response.status_code == 404

