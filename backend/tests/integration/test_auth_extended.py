"""Extended integration tests for auth endpoints"""
import pytest
from fastapi.testclient import TestClient


class TestAuthExtended:
    """Extended tests for authentication endpoints"""
    
    def test_register_with_password_too_long(self, client, test_db):
        """Test registration with password over 72 bytes"""
        # Create password over 72 bytes
        long_password = "a" * 100
        
        response = client.post("/api/auth/register", json={
            "username": "longpass",
            "email": "longpass@example.com",
            "password": long_password,
            "full_name": "Long Password User"
        })
        
        # Should either succeed (with truncation) or fail with appropriate error
        assert response.status_code in [201, 400]
        if response.status_code == 400:
            assert "72" in response.json()["detail"] or "довгий" in response.json()["detail"].lower()
    
    def test_register_with_exception_handling(self, client, test_db):
        """Test registration error handling"""
        # This tests the exception handling in register endpoint
        # First create a user
        client.post("/api/auth/register", json={
            "username": "existing",
            "email": "existing@example.com",
            "password": "password123"
        })
        
        # Try to register with same username (should trigger HTTPException)
        response = client.post("/api/auth/register", json={
            "username": "existing",
            "email": "different@example.com",
            "password": "password123"
        })
        assert response.status_code == 400
    
    def test_login_with_inactive_user(self, client, test_db):
        """Test login with inactive user"""
        from app.repositories.user_repository import UserRepository
        
        # Create inactive user
        user = UserRepository.create(
            test_db,
            username="inactive",
            email="inactive@example.com",
            password="password123"
        )
        user.is_active = False
        test_db.commit()
        
        # Try to login
        response = client.post("/api/auth/login", json={
            "username": "inactive",
            "password": "password123"
        })
        assert response.status_code == 403
    
    def test_get_current_user_info_endpoint(self, client, test_db):
        """Test /api/auth/me endpoint"""
        # Register and login
        client.post("/api/auth/register", json={
            "username": "meuser",
            "email": "me@example.com",
            "password": "password123",
            "full_name": "Me User"
        })
        login_response = client.post("/api/auth/login", json={
            "username": "meuser",
            "password": "password123"
        })
        token = login_response.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}
        
        # Get current user info
        response = client.get("/api/auth/me", headers=headers)
        assert response.status_code == 200
        user = response.json()
        assert user["username"] == "meuser"
        assert user["email"] == "me@example.com"

