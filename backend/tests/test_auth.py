"""Test suite for authentication endpoints."""
import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.core.security import security_manager


client = TestClient(app)


class TestAuthentication:
    """Tests for authentication endpoints."""

    def test_register_user(self):
        """Test user registration."""
        response = client.post(
            "/api/auth/register",
            json={
                "email": "test@example.com",
                "full_name": "Test User",
                "password": "TestPassword123!"
            }
        )
        assert response.status_code == 200
        assert "access_token" in response.json()
        assert "refresh_token" in response.json()
        assert response.json()["email"] == "test@example.com"

    def test_register_duplicate_email(self):
        """Test registration with duplicate email."""
        # Register first user
        client.post(
            "/api/auth/register",
            json={
                "email": "duplicate@example.com",
                "full_name": "First User",
                "password": "TestPassword123!"
            }
        )

        # Try to register with same email
        response = client.post(
            "/api/auth/register",
            json={
                "email": "duplicate@example.com",
                "full_name": "Second User",
                "password": "TestPassword123!"
            }
        )
        assert response.status_code == 400
        assert "already registered" in response.json()["detail"].lower()

    def test_login_success(self):
        """Test successful login."""
        # Register user first
        client.post(
            "/api/auth/register",
            json={
                "email": "login@example.com",
                "full_name": "Login Test",
                "password": "LoginPassword123!"
            }
        )

        # Login with correct credentials
        response = client.post(
            "/api/auth/login",
            json={
                "email": "login@example.com",
                "password": "LoginPassword123!"
            }
        )
        assert response.status_code == 200
        assert "access_token" in response.json()
        assert response.json()["email"] == "login@example.com"

    def test_login_wrong_password(self):
        """Test login with wrong password."""
        # Register user
        client.post(
            "/api/auth/register",
            json={
                "email": "wrong@example.com",
                "full_name": "Wrong Password Test",
                "password": "CorrectPassword123!"
            }
        )

        # Try login with wrong password
        response = client.post(
            "/api/auth/login",
            json={
                "email": "wrong@example.com",
                "password": "WrongPassword123!"
            }
        )
        assert response.status_code == 401
        assert "Invalid credentials" in response.json()["detail"]

    def test_login_nonexistent_user(self):
        """Test login with nonexistent user."""
        response = client.post(
            "/api/auth/login",
            json={
                "email": "nonexistent@example.com",
                "password": "AnyPassword123!"
            }
        )
        assert response.status_code == 401

    def test_password_hashing(self):
        """Test password hashing."""
        password = "TestPassword123!"
        hashed = security_manager.hash_password(password)

        # Verify hashing works
        assert hashed != password
        assert security_manager.verify_password(password, hashed)
        assert not security_manager.verify_password("WrongPassword", hashed)

    def test_jwt_token_creation(self):
        """Test JWT token creation."""
        data = {"sub": "test_user", "email": "test@example.com"}
        token = security_manager.create_access_token(data)

        # Verify token is valid
        payload = security_manager.verify_token(token)
        assert payload["sub"] == "test_user"
        assert payload["email"] == "test@example.com"

    def test_token_verification_invalid_token(self):
        """Test token verification with invalid token."""
        with pytest.raises(ValueError):
            security_manager.verify_token("invalid.token.here")

    def test_invalid_email_format(self):
        """Test registration with invalid email."""
        response = client.post(
            "/api/auth/register",
            json={
                "email": "invalid-email",
                "full_name": "Test User",
                "password": "TestPassword123!"
            }
        )
        assert response.status_code == 422  # Validation error

    def test_short_password(self):
        """Test registration with short password."""
        response = client.post(
            "/api/auth/register",
            json={
                "email": "test@example.com",
                "full_name": "Test User",
                "password": "short"
            }
        )
        assert response.status_code == 422


class TestSecurity:
    """Tests for security features."""

    def test_encryption_decryption(self):
        """Test data encryption and decryption."""
        original_data = "Sensitive information"
        encrypted = security_manager.encrypt_data(original_data)

        # Verify encryption works
        assert encrypted != original_data
        decrypted = security_manager.decrypt_data(encrypted)
        assert decrypted == original_data

    def test_key_derivation(self):
        """Test key derivation."""
        password = "MyPassword123!"
        key1, salt1 = security_manager.derive_key(password)
        key2, salt2 = security_manager.derive_key(password, salt1)

        # Same password with same salt should produce same key
        assert key1 == key2

    def test_different_salts_different_keys(self):
        """Test that different salts produce different keys."""
        password = "MyPassword123!"
        key1, salt1 = security_manager.derive_key(password)
        key2, salt2 = security_manager.derive_key(password)

        # Different salts should produce different keys
        assert salt1 != salt2
        assert key1 != key2
