"""Security utilities for authentication"""
from datetime import datetime, timedelta, timezone
from typing import Optional
from jose import JWTError, jwt
from passlib.context import CryptContext
from app.core.config import settings

# Налаштування CryptContext для bcrypt
# Використовуємо простий ініціалізатор без автоматичної детекції версії
# Це допомагає уникнути проблем з __about__ у деяких версіях bcrypt
pwd_context = CryptContext(
    schemes=["bcrypt"],
    deprecated="auto"
)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a password against its hash
    
    Bcrypt has a maximum password length of 72 bytes.
    This function ensures passwords are properly truncated if needed (same way as hashing).
    """
    # Ensure password is a string
    if not isinstance(plain_password, str):
        plain_password = str(plain_password)
    
    # Convert to bytes to check length
    password_bytes = plain_password.encode('utf-8')
    
    # Truncate to 72 bytes if necessary (same as hashing)
    if len(password_bytes) > 72:
        password_bytes = password_bytes[:72]
        plain_password = password_bytes.decode('utf-8', errors='ignore')
    
    # Використовуємо прямий виклик bcrypt для перевірки
    try:
        import bcrypt as bcrypt_lib
        return bcrypt_lib.checkpw(
            plain_password.encode('utf-8'),
            hashed_password.encode('utf-8')
        )
    except Exception:
        # Fallback to passlib if direct bcrypt fails
        return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password: str) -> str:
    """Hash a password
    
    Bcrypt has a maximum password length of 72 bytes.
    This function ensures passwords are properly truncated if needed.
    """
    # Ensure password is a string
    if not isinstance(password, str):
        password = str(password)
    
    # Convert to bytes to check length
    password_bytes = password.encode('utf-8')
    
    # Bcrypt has a hard limit of 72 bytes - truncate if longer
    # We do this BEFORE calling hash() to prevent passlib from throwing an error
    if len(password_bytes) > 72:
        password_bytes = password_bytes[:72]
        # Decode back to string, handling any encoding errors
        try:
            password = password_bytes.decode('utf-8')
        except UnicodeDecodeError:
            # If decoding fails (shouldn't happen with utf-8), use ignore
            password = password_bytes.decode('utf-8', errors='ignore')
    
    # Hash the password using bcrypt напряму, обходячи проблеми passlib
    # Це допомагає уникнути помилок з детекцією версії bcrypt
    import bcrypt as bcrypt_lib
    
    try:
        # Генеруємо сіль з 12 раундами (стандартна безпека)
        salt = bcrypt_lib.gensalt(rounds=12)
        # Хешуємо пароль (bcrypt автоматично обрізає до 72 байт)
        hashed = bcrypt_lib.hashpw(password.encode('utf-8'), salt)
        # Повертаємо як string (passlib очікує string для сумісності)
        return hashed.decode('utf-8')
    except Exception as e:
        # Fallback to passlib якщо прямий bcrypt не працює
        try:
            return pwd_context.hash(password)
        except Exception as e2:
            raise ValueError(f"Password hashing failed: {str(e2)}")

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    """Create JWT access token"""
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.now(timezone.utc) + expires_delta
    else:
        expire = datetime.now(timezone.utc) + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    
    # JWT expects exp as timestamp (int), not datetime
    # Convert datetime to timestamp
    to_encode.update({"exp": int(expire.timestamp())})
    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    return encoded_jwt

def decode_access_token(token: str) -> Optional[dict]:
    """Decode and verify JWT token"""
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        return payload
    except JWTError:
        return None

