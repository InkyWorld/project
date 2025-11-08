"""Integration tests for categories API endpoints"""
import pytest
from fastapi.testclient import TestClient
from uuid import uuid4


class TestCategoriesAPI:
    """Integration tests for categories endpoints"""
    
    def test_get_categories(self, client, test_db):
        """Test getting all categories"""
        # Register and login
        client.post("/api/auth/register", json={
            "username": "categoryuser",
            "email": "category@example.com",
            "password": "password123"
        })
        login_response = client.post("/api/auth/login", json={
            "username": "categoryuser",
            "password": "password123"
        })
        token = login_response.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}
        
        # Get categories (should be empty initially)
        response = client.get("/api/categories", headers=headers)
        assert response.status_code == 200
        assert isinstance(response.json(), list)
    
    def test_create_category(self, client, test_db):
        """Test creating a category"""
        # Register and login
        client.post("/api/auth/register", json={
            "username": "categoryuser2",
            "email": "category2@example.com",
            "password": "password123"
        })
        login_response = client.post("/api/auth/login", json={
            "username": "categoryuser2",
            "password": "password123"
        })
        token = login_response.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}
        
        # Create category
        response = client.post("/api/categories", json={
            "name": "Work",
            "color": "#FF0000"
        }, headers=headers)
        assert response.status_code == 201
        category = response.json()
        assert category["name"] == "Work"
        assert category["color"] == "#FF0000"
        assert "id" in category
    
    def test_get_category_by_id(self, client, test_db):
        """Test getting category by ID"""
        # Register and login
        client.post("/api/auth/register", json={
            "username": "categoryuser3",
            "email": "category3@example.com",
            "password": "password123"
        })
        login_response = client.post("/api/auth/login", json={
            "username": "categoryuser3",
            "password": "password123"
        })
        token = login_response.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}
        
        # Create category
        create_response = client.post("/api/categories", json={
            "name": "Personal",
            "color": "#00FF00"
        }, headers=headers)
        category_id = create_response.json()["id"]
        
        # Get category
        response = client.get(f"/api/categories/{category_id}", headers=headers)
        assert response.status_code == 200
        category = response.json()
        assert category["name"] == "Personal"
        assert category["id"] == category_id
    
    def test_get_category_not_found(self, client, test_db):
        """Test getting non-existent category"""
        # Register and login
        client.post("/api/auth/register", json={
            "username": "categoryuser4",
            "email": "category4@example.com",
            "password": "password123"
        })
        login_response = client.post("/api/auth/login", json={
            "username": "categoryuser4",
            "password": "password123"
        })
        token = login_response.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}
        
        # Try to get non-existent category
        fake_category_id = uuid4()
        response = client.get(f"/api/categories/{fake_category_id}", headers=headers)
        assert response.status_code == 404
    
    def test_get_category_unauthorized(self, client, test_db):
        """Test getting category from another user"""
        # Create first user and category
        client.post("/api/auth/register", json={
            "username": "user5",
            "email": "user5@example.com",
            "password": "password123"
        })
        login1 = client.post("/api/auth/login", json={
            "username": "user5",
            "password": "password123"
        })
        token1 = login1.json()["access_token"]
        headers1 = {"Authorization": f"Bearer {token1}"}
        
        create_response = client.post("/api/categories", json={
            "name": "Private Category",
            "color": "#0000FF"
        }, headers=headers1)
        category_id = create_response.json()["id"]
        
        # Create second user
        client.post("/api/auth/register", json={
            "username": "user6",
            "email": "user6@example.com",
            "password": "password123"
        })
        login2 = client.post("/api/auth/login", json={
            "username": "user6",
            "password": "password123"
        })
        token2 = login2.json()["access_token"]
        headers2 = {"Authorization": f"Bearer {token2}"}
        
        # Try to get category from user1
        response = client.get(f"/api/categories/{category_id}", headers=headers2)
        assert response.status_code == 404
    
    def test_delete_category(self, client, test_db):
        """Test deleting a category"""
        # Register and login
        client.post("/api/auth/register", json={
            "username": "categoryuser5",
            "email": "category5@example.com",
            "password": "password123"
        })
        login_response = client.post("/api/auth/login", json={
            "username": "categoryuser5",
            "password": "password123"
        })
        token = login_response.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}
        
        # Create category
        create_response = client.post("/api/categories", json={
            "name": "To Delete",
            "color": "#FFFF00"
        }, headers=headers)
        category_id = create_response.json()["id"]
        
        # Delete category
        response = client.delete(f"/api/categories/{category_id}", headers=headers)
        assert response.status_code == 204
        
        # Verify category is deleted
        get_response = client.get(f"/api/categories/{category_id}", headers=headers)
        assert get_response.status_code == 404
    
    def test_delete_category_not_found(self, client, test_db):
        """Test deleting non-existent category"""
        # Register and login
        client.post("/api/auth/register", json={
            "username": "categoryuser6",
            "email": "category6@example.com",
            "password": "password123"
        })
        login_response = client.post("/api/auth/login", json={
            "username": "categoryuser6",
            "password": "password123"
        })
        token = login_response.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}
        
        # Try to delete non-existent category
        fake_category_id = uuid4()
        response = client.delete(f"/api/categories/{fake_category_id}", headers=headers)
        assert response.status_code == 404

