"""Unit tests for security utilities"""
import pytest
from datetime import datetime, timedelta
from app.core.security import (
    get_password_hash,
    verify_password,
    create_access_token,
    decode_access_token
)
from app.core.config import settings


class TestPasswordHashing:
    """Tests for password hashing and verification"""
    
    def test_hash_password(self):
        """Test password hashing"""
        password = "test_password_123"
        hashed = get_password_hash(password)
        
        assert hashed != password
        assert len(hashed) > 0
        assert hashed.startswith("$2b$")  # bcrypt hash format
    
    def test_verify_password_correct(self):
        """Test password verification with correct password"""
        password = "test_password_123"
        hashed = get_password_hash(password)
        
        assert verify_password(password, hashed) is True
    
    def test_verify_password_incorrect(self):
        """Test password verification with incorrect password"""
        password = "test_password_123"
        wrong_password = "wrong_password"
        hashed = get_password_hash(password)
        
        assert verify_password(wrong_password, hashed) is False
    
    def test_hash_different_passwords_different_hashes(self):
        """Test that different passwords produce different hashes"""
        password1 = "password1"
        password2 = "password2"
        
        hash1 = get_password_hash(password1)
        hash2 = get_password_hash(password2)
        
        assert hash1 != hash2
    
    def test_hash_same_password_different_salts(self):
        """Test that same password produces different hashes (due to salt)"""
        password = "same_password"
        
        hash1 = get_password_hash(password)
        hash2 = get_password_hash(password)
        
        # Hashes should be different due to random salt
        assert hash1 != hash2
        # But both should verify correctly
        assert verify_password(password, hash1) is True
        assert verify_password(password, hash2) is True
    
    def test_password_max_length(self):
        """Test password hashing with maximum length (72 bytes)"""
        # Create a password exactly 72 bytes
        password = "a" * 72
        hashed = get_password_hash(password)
        
        assert verify_password(password, hashed) is True
    
    def test_password_over_max_length(self):
        """Test password hashing with password over 72 bytes (should truncate)"""
        # Create a password over 72 bytes
        password = "a" * 100
        hashed = get_password_hash(password)
        
        # Should still work (truncated to 72 bytes)
        assert verify_password(password[:72], hashed) is True


class TestJWTTokens:
    """Tests for JWT token creation and decoding"""
    
    def test_create_access_token(self):
        """Test JWT token creation"""
        data = {"sub": "test_user", "user_id": "123"}
        token = create_access_token(data)
        
        assert token is not None
        assert isinstance(token, str)
        assert len(token) > 0
        # JWT tokens have 3 parts separated by dots
        assert len(token.split('.')) == 3
    
    def test_decode_access_token(self):
        """Test JWT token decoding"""
        data = {"sub": "test_user", "user_id": "123"}
        token = create_access_token(data)
        
        decoded = decode_access_token(token)
        
        assert decoded is not None
        assert decoded["sub"] == "test_user"
        assert decoded["user_id"] == "123"
        assert "exp" in decoded
    
    def test_decode_invalid_token(self):
        """Test decoding invalid token"""
        invalid_token = "invalid_token_string"
        decoded = decode_access_token(invalid_token)
        
        assert decoded is None
    
    def test_token_expiration(self):
        """Test token expiration"""
        data = {"sub": "test_user"}
        # Create token with very short expiration
        expires_delta = timedelta(seconds=1)
        token = create_access_token(data, expires_delta=expires_delta)
        
        # Token should be valid immediately
        decoded = decode_access_token(token)
        assert decoded is not None
        
        # Wait for expiration (in real test, you might use time mocking)
        import time
        time.sleep(2)
        
        # Token should be invalid after expiration
        decoded = decode_access_token(token)
        assert decoded is None
    
    def test_token_with_custom_expiration(self):
        """Test token with custom expiration time"""
        from datetime import timezone
        
        data = {"sub": "test_user"}
        expires_delta = timedelta(hours=2)
        
        # Capture time before token creation (ignore microseconds for comparison)
        before_creation = datetime.now(timezone.utc).replace(microsecond=0)
        token = create_access_token(data, expires_delta=expires_delta)
        after_creation = datetime.now(timezone.utc).replace(microsecond=0)
        
        decoded = decode_access_token(token)
        assert decoded is not None
        
        # Check expiration time
        exp_timestamp = decoded["exp"]
        # exp is in UTC timestamp, convert to UTC datetime (ignore microseconds)
        exp_datetime = datetime.fromtimestamp(exp_timestamp, tz=timezone.utc).replace(microsecond=0)
        
        # Expected expiration should be between before_creation + delta and after_creation + delta
        expected_min = before_creation + expires_delta
        expected_max = after_creation + expires_delta
        
        # Should be within the time range (accounting for execution time)
        assert expected_min <= exp_datetime <= expected_max

