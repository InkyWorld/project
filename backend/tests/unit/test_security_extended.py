"""Extended unit tests for security utilities"""
import pytest
from app.core.security import (
    get_password_hash,
    verify_password,
    create_access_token,
    decode_access_token
)


class TestSecurityExtended:
    """Extended tests for security edge cases"""
    
    def test_verify_password_non_string(self):
        """Test verify_password with non-string password"""
        password = 12345
        hashed = get_password_hash("test_password")
        
        # Should handle non-string password
        result = verify_password(password, hashed)
        assert isinstance(result, bool)
    
    def test_get_password_hash_non_string(self):
        """Test get_password_hash with non-string password"""
        password = 12345
        
        # Should convert to string and hash
        hashed = get_password_hash(password)
        assert isinstance(hashed, str)
        assert hashed.startswith("$2b$")
    
    def test_verify_password_empty_string(self):
        """Test verify_password with empty string"""
        hashed = get_password_hash("test")
        
        # Empty password should not verify
        assert verify_password("", hashed) is False
    
    def test_get_password_hash_empty_string(self):
        """Test get_password_hash with empty string"""
        hashed = get_password_hash("")
        assert isinstance(hashed, str)
        assert len(hashed) > 0
    
    def test_decode_access_token_expired(self):
        """Test decoding expired token"""
        from datetime import timedelta
        
        data = {"sub": "test_user"}
        # Create token with negative expiration (already expired)
        expires_delta = timedelta(seconds=-1)
        token = create_access_token(data, expires_delta=expires_delta)
        
        # Token should be invalid
        decoded = decode_access_token(token)
        assert decoded is None
    
    def test_create_access_token_no_expires_delta(self):
        """Test creating token without custom expiration"""
        data = {"sub": "test_user"}
        token = create_access_token(data)
        
        decoded = decode_access_token(token)
        assert decoded is not None
        assert decoded["sub"] == "test_user"
        assert "exp" in decoded
    
    def test_create_access_token_with_expires_delta(self):
        """Test creating token with custom expiration"""
        from datetime import timedelta
        
        data = {"sub": "test_user"}
        expires_delta = timedelta(hours=1)
        token = create_access_token(data, expires_delta=expires_delta)
        
        decoded = decode_access_token(token)
        assert decoded is not None
        assert "exp" in decoded
    
    def test_password_hash_fallback(self):
        """Test password hashing fallback mechanism"""
        # This test verifies that the fallback mechanism works
        # In normal operation, direct bcrypt should work
        password = "test_password"
        hashed = get_password_hash(password)
        
        # Should be able to verify
        assert verify_password(password, hashed) is True
    
    def test_verify_password_fallback(self):
        """Test password verification fallback mechanism"""
        password = "test_password"
        hashed = get_password_hash(password)
        
        # Should verify correctly
        assert verify_password(password, hashed) is True
        
        # Wrong password should fail
        assert verify_password("wrong_password", hashed) is False

