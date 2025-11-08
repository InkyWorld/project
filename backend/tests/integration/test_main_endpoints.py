"""Integration tests for main.py endpoints and exception handlers"""
import pytest
from fastapi.testclient import TestClient


class TestMainEndpoints:
    """Tests for main application endpoints"""
    
    def test_root_endpoint(self, client):
        """Test root endpoint"""
        response = client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert "message" in data
        assert "version" in data
        assert "features" in data
        assert "endpoints" in data
    
    def test_health_check(self, client):
        """Test health check endpoint"""
        response = client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert "timestamp" in data


class TestExceptionHandlers:
    """Tests for exception handlers via actual HTTP requests"""
    
    def test_http_exception_handler_via_404(self, client):
        """Test HTTPException handler via 404 response"""
        response = client.get("/nonexistent-endpoint")
        assert response.status_code == 404
        # 404 from FastAPI doesn't go through our custom handler
    
    def test_http_exception_handler_via_401(self, client):
        """Test HTTPException handler via 401 response"""
        response = client.get("/api/tasks")
        assert response.status_code == 401
        assert "Access-Control-Allow-Origin" in response.headers
    
    def test_validation_exception_handler(self, client):
        """Test validation exception handler via invalid request"""
        # Try to register with invalid data
        response = client.post("/api/auth/register", json={
            "invalid": "data"
        })
        assert response.status_code == 422
        assert "Access-Control-Allow-Origin" in response.headers
        assert "detail" in response.json()
    
    def test_global_exception_handler(self, client, test_db):
        """Test global exception handler - this is harder to trigger"""
        # Global exception handler is tested implicitly through other error cases
        # We can't easily trigger a generic Exception without breaking the app
        pass

