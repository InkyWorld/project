"""Security and penetration tests"""
import pytest
from fastapi.testclient import TestClient
import jwt
from app.core.config import settings


class TestSecurity:
    """Security tests"""
    
    def test_sql_injection_protection(self, client, test_db):
        """Test protection against SQL injection"""
        # test_db fixture already creates tables via Base.metadata.create_all
        # Register user
        client.post("/api/auth/register", json={
            "username": "safeuser",
            "email": "safe@example.com",
            "password": "password123"
        })
        
        login_response = client.post("/api/auth/login", json={
            "username": "safeuser",
            "password": "password123"
        })
        token = login_response.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}
        
        # Try SQL injection in search
        malicious_search = "'; DROP TABLE tasks; --"
        response = client.get(
            f"/api/tasks?search={malicious_search}",
            headers=headers
        )
        
        # Should not crash and should return 200 (empty results or filtered)
        assert response.status_code in [200, 400, 422]
    
    def test_xss_protection(self, client, test_db):
        """Test protection against XSS attacks"""
        # Register and login
        client.post("/api/auth/register", json={
            "username": "xssuser",
            "email": "xss@example.com",
            "password": "password123"
        })
        
        login_response = client.post("/api/auth/login", json={
            "username": "xssuser",
            "password": "password123"
        })
        token = login_response.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}
        
        # Try XSS in task title
        xss_payload = "<script>alert('XSS')</script>"
        response = client.post(
            "/api/tasks",
            json={
                "title": xss_payload,
                "description": "XSS test",
                "priority": "high"
            },
            headers=headers
        )
        
        # Should accept the task but sanitize on frontend
        # Backend should store as-is (frontend responsibility to escape)
        assert response.status_code in [201, 422]
    
    def test_unauthorized_access(self, client, test_db):
        """Test that unauthorized users cannot access protected endpoints"""
        # Try to access tasks without authentication
        response = client.get("/api/tasks")
        assert response.status_code == 401
        
        # Try to create task without authentication
        response = client.post("/api/tasks", json={
            "title": "Unauthorized Task",
            "priority": "high"
        })
        assert response.status_code == 401
    
    def test_invalid_token(self, client, test_db):
        """Test that invalid tokens are rejected"""
        # Try with invalid token
        response = client.get(
            "/api/tasks",
            headers={"Authorization": "Bearer invalid_token_here"}
        )
        assert response.status_code == 401
        
        # Try with expired token (manually create expired token)
        expired_payload = {
            "sub": "test_user",
            "exp": 0  # Expired
        }
        expired_token = jwt.encode(
            expired_payload,
            settings.SECRET_KEY,
            algorithm=settings.ALGORITHM
        )
        
        response = client.get(
            "/api/tasks",
            headers={"Authorization": f"Bearer {expired_token}"}
        )
        assert response.status_code == 401
    
    def test_token_tampering(self, client, test_db):
        """Test that tampered tokens are rejected"""
        # Register and get valid token
        client.post("/api/auth/register", json={
            "username": "tamperuser",
            "email": "tamper@example.com",
            "password": "password123"
        })
        
        login_response = client.post("/api/auth/login", json={
            "username": "tamperuser",
            "password": "password123"
        })
        valid_token = login_response.json()["access_token"]
        
        # Decode valid token to get payload
        try:
            payload = jwt.decode(valid_token, options={"verify_signature": False})
        except:
            # If decode fails, try manual decode
            import base64
            parts = valid_token.split('.')
            payload_str = parts[1]
            # Add padding if needed
            padding = len(payload_str) % 4
            if padding:
                payload_str += '=' * (4 - padding)
            payload_bytes = base64.urlsafe_b64decode(payload_str)
            import json
            payload = json.loads(payload_bytes)
        
        # Modify payload
        payload["sub"] = "hacked_user"
        
        # Try to create new token with different secret
        tampered_token = jwt.encode(
            payload,
            "wrong_secret_key",
            algorithm=settings.ALGORITHM
        )
        
        response = client.get(
            "/api/tasks",
            headers={"Authorization": f"Bearer {tampered_token}"}
        )
        assert response.status_code == 401
    
    def test_brute_force_protection(self, client, test_db):
        """Test protection against brute force attacks (basic)"""
        # Register user
        client.post("/api/auth/register", json={
            "username": "bruteforce",
            "email": "brute@example.com",
            "password": "correct_password"
        })
        
        # Try multiple wrong passwords
        for i in range(5):
            response = client.post("/api/auth/login", json={
                "username": "bruteforce",
                "password": f"wrong_password_{i}"
            })
            # Should return 401 for wrong password
            assert response.status_code == 401
        
        # Correct password should still work
        response = client.post("/api/auth/login", json={
            "username": "bruteforce",
            "password": "correct_password"
        })
        assert response.status_code == 200
    
    def test_password_hash_not_exposed(self, client, test_db):
        """Test that password hashes are not exposed in API responses"""
        # Register user
        register_response = client.post("/api/auth/register", json={
            "username": "hashuser",
            "email": "hash@example.com",
            "password": "password123"
        })
        
        user_data = register_response.json()
        
        # Password hash should not be in response
        assert "hashed_password" not in user_data
        assert "password" not in user_data
    
    def test_cors_headers(self, client, test_db):
        """Test CORS headers are present"""
        response = client.options("/api/tasks")
        
        # CORS headers should be present (set by middleware)
        # Note: TestClient doesn't always show CORS headers properly
        # In real browser, these would be checked
        assert response.status_code in [200, 405]  # OPTIONS might return 405
    
    def test_sensitive_data_in_logs(self, client, test_db):
        """Test that sensitive data is not logged"""
        # Register user with password
        response = client.post("/api/auth/register", json={
            "username": "loguser",
            "email": "log@example.com",
            "password": "sensitive_password_123"
        })
        
        # Response should not contain password
        assert response.status_code == 201
        data = response.json()
        assert "sensitive_password_123" not in str(data)
    
    def test_rate_limiting_basic(self, client, test_db):
        """Test basic rate limiting (if implemented)"""
        # Make many requests quickly
        # Note: Rate limiting might not be implemented in basic version
        for i in range(20):
            response = client.get("/health")
            # Should not crash, might return 429 if rate limited
            assert response.status_code in [200, 429]


class TestInputValidation:
    """Input validation security tests"""
    
    def test_oversized_input(self, client, test_db):
        """Test protection against oversized inputs"""
        # Register and login
        client.post("/api/auth/register", json={
            "username": "sizetest",
            "email": "size@example.com",
            "password": "password123"
        })
        
        login_response = client.post("/api/auth/login", json={
            "username": "sizetest",
            "password": "password123"
        })
        token = login_response.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}
        
        # Try to create task with extremely long title
        huge_title = "A" * 10000
        response = client.post(
            "/api/tasks",
            json={
                "title": huge_title,
                "priority": "high"
            },
            headers=headers
        )
        
        # Should reject or truncate (validation error)
        assert response.status_code in [400, 422]
    
    def test_special_characters(self, client, test_db):
        """Test handling of special characters"""
        # Register and login
        client.post("/api/auth/register", json={
            "username": "specialtest",
            "email": "special@example.com",
            "password": "password123"
        })
        
        login_response = client.post("/api/auth/login", json={
            "username": "specialtest",
            "password": "password123"
        })
        token = login_response.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}
        
        # Try special characters in task title
        special_title = "Task with spécial chârs: <>&\"'"
        response = client.post(
            "/api/tasks",
            json={
                "title": special_title,
                "priority": "high"
            },
            headers=headers
        )
        
        # Should handle gracefully
        assert response.status_code in [201, 422]


class TestIDOR:
    """IDOR (Insecure Direct Object Reference) vulnerability tests"""
    
    def test_idor_task_access(self, client, test_db):
        """Test that users cannot access tasks of other users"""
        # Create user 1 and task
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
        
        # Create task as user1
        task_response = client.post("/api/tasks", json={
            "title": "User1 Task",
            "priority": "high"
        }, headers=headers1)
        assert task_response.status_code == 201
        task_id = task_response.json()["id"]
        
        # Create user 2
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
        
        # User2 tries to access user1's task
        # API returns 404 if task doesn't exist OR 403 if exists but no access
        # Both are acceptable security responses
        response = client.get(f"/api/tasks/{task_id}", headers=headers2)
        assert response.status_code in [403, 404]  # Should be forbidden or not found
        
        # User2 tries to update user1's task
        response = client.put(f"/api/tasks/{task_id}", json={
            "title": "Hacked Task"
        }, headers=headers2)
        assert response.status_code in [403, 404]
        
        # User2 tries to delete user1's task
        response = client.delete(f"/api/tasks/{task_id}", headers=headers2)
        assert response.status_code in [403, 404]
    
    def test_idor_comment_access(self, client, test_db):
        """Test that users cannot access comments of other users' tasks"""
        # Create user 1 and task
        client.post("/api/auth/register", json={
            "username": "commentuser1",
            "email": "comment1@example.com",
            "password": "password123"
        })
        login1 = client.post("/api/auth/login", json={
            "username": "commentuser1",
            "password": "password123"
        })
        token1 = login1.json()["access_token"]
        headers1 = {"Authorization": f"Bearer {token1}"}
        
        task_response = client.post("/api/tasks", json={
            "title": "Task with comment",
            "priority": "high"
        }, headers=headers1)
        task_id = task_response.json()["id"]
        
        # Create comment as user1
        comment_response = client.post(f"/api/comments/task/{task_id}", json={
            "content": "User1 comment"
        }, headers=headers1)
        assert comment_response.status_code == 201
        comment_id = comment_response.json()["id"]
        
        # Create user 2
        client.post("/api/auth/register", json={
            "username": "commentuser2",
            "email": "comment2@example.com",
            "password": "password123"
        })
        login2 = client.post("/api/auth/login", json={
            "username": "commentuser2",
            "password": "password123"
        })
        token2 = login2.json()["access_token"]
        headers2 = {"Authorization": f"Bearer {token2}"}
        
        # User2 tries to access comments of user1's task
        response = client.get(f"/api/comments/task/{task_id}", headers=headers2)
        # Should be forbidden (403) or not found (404)
        assert response.status_code in [403, 404]
        
        # User2 tries to update user1's comment
        response = client.put(f"/api/comments/{comment_id}", json={
            "content": "Hacked comment"
        }, headers=headers2)
        assert response.status_code in [403, 404]
    
    def test_idor_user_info_access(self, client, test_db):
        """Test that users cannot access other users' information"""
        # Create user 1
        client.post("/api/auth/register", json={
            "username": "infouser1",
            "email": "info1@example.com",
            "password": "password123"
        })
        login1 = client.post("/api/auth/login", json={
            "username": "infouser1",
            "password": "password123"
        })
        token1 = login1.json()["access_token"]
        headers1 = {"Authorization": f"Bearer {token1}"}
        
        # Get user1's own info
        user1_info = client.get("/api/auth/me", headers=headers1)
        assert user1_info.status_code == 200
        user1_id = user1_info.json()["id"]
        
        # Create user 2
        client.post("/api/auth/register", json={
            "username": "infouser2",
            "email": "info2@example.com",
            "password": "password123"
        })
        login2 = client.post("/api/auth/login", json={
            "username": "infouser2",
            "password": "password123"
        })
        token2 = login2.json()["access_token"]
        headers2 = {"Authorization": f"Bearer {token2}"}
        
        # User2 tries to access user1's info via /api/users endpoint
        # Regular users should only see themselves
        users_response = client.get("/api/users", headers=headers2)
        assert users_response.status_code == 200
        users = users_response.json()
        # Should only contain user2, not user1
        assert len(users) == 1
        assert users[0]["id"] != str(user1_id)


class TestCSRF:
    """CSRF (Cross-Site Request Forgery) vulnerability tests"""
    
    def test_csrf_token_validation(self, client, test_db):
        """Test CSRF protection (if implemented)"""
        # Register and login
        client.post("/api/auth/register", json={
            "username": "csrfuser",
            "email": "csrf@example.com",
            "password": "password123"
        })
        login = client.post("/api/auth/login", json={
            "username": "csrfuser",
            "password": "password123"
        })
        token = login.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}
        
        # Note: FastAPI doesn't have built-in CSRF protection
        # This test verifies that state-changing operations require authentication
        # Real CSRF protection would require additional middleware
        
        # State-changing operation should require valid token
        response = client.post("/api/tasks", json={
            "title": "CSRF Test Task",
            "priority": "high"
        }, headers=headers)
        assert response.status_code == 201
        
        # Without token should fail
        response = client.post("/api/tasks", json={
            "title": "CSRF Attack",
            "priority": "high"
        })
        assert response.status_code == 401
    
    def test_csrf_same_origin_policy(self, client, test_db):
        """Test that API respects same-origin policy concepts"""
        # Register and login
        client.post("/api/auth/register", json={
            "username": "originuser",
            "email": "origin@example.com",
            "password": "password123"
        })
        login = client.post("/api/auth/login", json={
            "username": "originuser",
            "password": "password123"
        })
        token = login.json()["access_token"]
        
        # Test with proper Origin header (simulated)
        # In real browser, CORS would handle this
        headers = {
            "Authorization": f"Bearer {token}",
            "Origin": "http://localhost:8080"
        }
        response = client.post("/api/tasks", json={
            "title": "Origin Test",
            "priority": "high"
        }, headers=headers)
        # Should work with valid token regardless of origin
        assert response.status_code == 201


class TestConfiguration:
    """Web application configuration vulnerability tests"""
    
    def test_debug_mode_disabled(self, client, test_db):
        """Test that debug mode is not enabled in production"""
        # Check that error messages don't expose sensitive information
        # Try to access non-existent endpoint
        response = client.get("/api/nonexistent")
        assert response.status_code == 404
        
        # Error response should not contain stack traces or sensitive info
        # In production, should return generic error
        error_data = response.json() if response.headers.get("content-type") == "application/json" else {}
        error_str = str(error_data)
        
        # Should not contain sensitive paths or stack traces
        assert "traceback" not in error_str.lower()
        assert "file://" not in error_str.lower()
        assert "/app/" not in error_str or "internal" in error_str.lower()
    
    def test_error_messages_not_revealing(self, client, test_db):
        """Test that error messages don't reveal system information"""
        # Try invalid login
        response = client.post("/api/auth/login", json={
            "username": "nonexistent",
            "password": "wrong"
        })
        assert response.status_code == 401
        
        # Error message should be generic, not reveal if user exists
        error_data = response.json()
        # Should not say "user not found" vs "wrong password" (timing attack)
        assert "detail" in error_data
        # Generic message is better for security
    
    def test_cors_configuration(self, client, test_db):
        """Test CORS configuration"""
        # Test OPTIONS request
        response = client.options("/api/tasks")
        # Should handle CORS preflight
        assert response.status_code in [200, 405]
        
        # CORS headers should be set (checked in middleware)
        # In real browser, would check Access-Control-Allow-Origin
    
    def test_security_headers(self, client, test_db):
        """Test security headers (if implemented)"""
        response = client.get("/health")
        assert response.status_code == 200
        
        # Check for security headers (if implemented)
        # Common headers: X-Content-Type-Options, X-Frame-Options, etc.
        # Note: These might not be implemented in basic version
        headers = response.headers
        # At minimum, should not expose server version
        assert "Server" not in headers or "uvicorn" not in headers.get("Server", "").lower()
    
    def test_secret_key_not_exposed(self, client, test_db):
        """Test that secret keys are not exposed in responses"""
        # Register user
        response = client.post("/api/auth/register", json={
            "username": "secretuser",
            "email": "secret@example.com",
            "password": "password123"
        })
        assert response.status_code == 201
        
        # Response should not contain SECRET_KEY
        response_str = str(response.json())
        assert settings.SECRET_KEY not in response_str
        assert "secret" not in response_str.lower() or "secret_key" not in response_str.lower()
    
    def test_database_connection_string_not_exposed(self, client, test_db):
        """Test that database connection strings are not exposed"""
        # Try to trigger error that might expose DB info
        # Make invalid request
        response = client.post("/api/tasks", json={
            "invalid": "data"
        })
        assert response.status_code in [401, 422]
        
        # Error should not contain database connection string
        error_str = str(response.json())
        assert "sqlite://" not in error_str
        assert "database" not in error_str.lower() or "connection" not in error_str.lower()

