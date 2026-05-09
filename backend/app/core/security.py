"""Security utilities for encryption, JWT tokens, and password hashing."""
from datetime import datetime, timedelta
from typing import Optional, Dict, Any
from jose import JWTError, jwt
from passlib.context import CryptContext
from cryptography.fernet import Fernet
import hashlib
import hmac
import os
import base64

from .config import get_settings

settings = get_settings()

# Password hashing
pwd_context = CryptContext(schemes=["pbkdf2_sha256"], deprecated="auto")


class SecurityManager:
    """Manages all security operations including encryption, hashing, and tokens."""

    @staticmethod
    def hash_password(password: str) -> str:
        """Hash a password using a stable password-hashing scheme."""
        return pwd_context.hash(password)

    @staticmethod
    def verify_password(plain_password: str, hashed_password: str) -> bool:
        """Verify a password against its hash."""
        return pwd_context.verify(plain_password, hashed_password)

    @staticmethod
    def create_access_token(data: Dict[str, Any], expires_delta: Optional[timedelta] = None) -> str:
        """Create a JWT access token."""
        to_encode = data.copy()
        if expires_delta:
            expire = datetime.utcnow() + expires_delta
        else:
            expire = datetime.utcnow() + timedelta(
                minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES
            )
        to_encode.update({"exp": expire})
        encoded_jwt = jwt.encode(
            to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM
        )
        return encoded_jwt

    @staticmethod
    def create_refresh_token(data: Dict[str, Any]) -> str:
        """Create a JWT refresh token."""
        to_encode = data.copy()
        expire = datetime.utcnow() + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)
        to_encode.update({"exp": expire, "type": "refresh"})
        encoded_jwt = jwt.encode(
            to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM
        )
        return encoded_jwt

    @staticmethod
    def verify_token(token: str) -> Dict[str, Any]:
        """Verify and decode a JWT token."""
        try:
            payload = jwt.decode(
                token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM]
            )
            return payload
        except JWTError:
            raise ValueError("Invalid token")

    @staticmethod
    def derive_key(password: str, salt: bytes = None) -> tuple[bytes, bytes]:
        """Derive encryption key from password using PBKDF2."""
        if salt is None:
            salt = os.urandom(16)
        
        # Use hashlib.pbkdf2_hmac instead
        key = hashlib.pbkdf2_hmac(
            'sha256',
            password.encode(),
            salt,
            100000
        )
        return key, salt

    @staticmethod
    def encrypt_data(data: str, key: str = None) -> str:
        """Encrypt data using Fernet (symmetric encryption)."""
        if key is None:
            key = settings.ENCRYPTION_KEY
        
        # Ensure key is valid Fernet key
        if isinstance(key, str):
            key = base64.urlsafe_b64encode(key.encode().ljust(32)[:32])
        
        cipher = Fernet(key)
        encrypted = cipher.encrypt(data.encode())
        return encrypted.decode()

    @staticmethod
    def decrypt_data(encrypted_data: str, key: str = None) -> str:
        """Decrypt data using Fernet."""
        if key is None:
            key = settings.ENCRYPTION_KEY
        
        if isinstance(key, str):
            key = base64.urlsafe_b64encode(key.encode().ljust(32)[:32])
        
        cipher = Fernet(key)
        decrypted = cipher.decrypt(encrypted_data.encode())
        return decrypted.decode()


class EncryptionManager:
    """Handles end-to-end encryption for files and documents."""

    @staticmethod
    def generate_file_key() -> str:
        """Generate a random encryption key for file encryption."""
        return Fernet.generate_key().decode()

    @staticmethod
    def encrypt_file_content(content: bytes, key: str) -> bytes:
        """Encrypt file content."""
        cipher = Fernet(key.encode())
        return cipher.encrypt(content)

    @staticmethod
    def decrypt_file_content(encrypted_content: bytes, key: str) -> bytes:
        """Decrypt file content."""
        cipher = Fernet(key.encode())
        return cipher.decrypt(encrypted_content)


# Initialize security manager
security_manager = SecurityManager()
encryption_manager = EncryptionManager()
