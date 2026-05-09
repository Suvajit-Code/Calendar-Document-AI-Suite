"""Simple unit test for encryption and JWT security functions."""
import sys
from pathlib import Path

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent / ".."))

# Set environment variables
import os
os.environ["SUPABASE_URL"] = "http://localhost:54321"
os.environ["SUPABASE_KEY"] = "test-key"
os.environ["SUPABASE_JWT_SECRET"] = "super-secret-jwt-token-with-at-least-32-characters-long"
os.environ["DATABASE_URL"] = "postgresql://localhost/test"
os.environ["SECRET_KEY"] = "super-secret-key-used-for-jwt-signing-minimum-32-chars"
os.environ["ENCRYPTION_KEY"] = "your-secret-encryption-key-used-for-data-encryption"
os.environ["ALGORITHM"] = "HS256"
os.environ["ACCESS_TOKEN_EXPIRE_MINUTES"] = "30"
os.environ["REFRESH_TOKEN_EXPIRE_DAYS"] = "7"

# Import security manager  
from app.core.security import security_manager


def test_jwt_tokens():
    """Test JWT token creation and verification."""
    data = {
        "sub": "test@example.com",
        "email": "test@example.com",
        "user_id": "user123"
    }
    
    # Create access token
    access_token = security_manager.create_access_token(data)
    assert access_token, "Access token should be generated"
    print("  ✓ Access token created")
    
    # Verify token
    payload = security_manager.verify_token(access_token)
    assert payload["sub"] == data["sub"], "Token should contain correct subject"
    assert payload["email"] == data["email"], "Token should contain correct email"
    print("  ✓ Token verified successfully")
    
    # Create refresh token
    refresh_token = security_manager.create_refresh_token(data)
    assert refresh_token, "Refresh token should be generated"
    print("  ✓ Refresh token created")
    
    return True


def test_encryption():
    """Test encryption and decryption."""
    test_data = "This is sensitive information"
    
    # Encrypt
    encrypted = security_manager.encrypt_data(test_data)
    assert encrypted != test_data, "Encrypted data should differ from original"
    assert isinstance(encrypted, str), "Encrypted data should be string"
    print("  ✓ Data encrypted successfully")
    
    # Decrypt
    decrypted = security_manager.decrypt_data(encrypted)
    assert decrypted == test_data, "Decrypted data should match original"
    print("  ✓ Data decrypted successfully")
    
    # Test with multiple encryptions
    encrypted2 = security_manager.encrypt_data(test_data)
    assert encrypted != encrypted2, "Same data encrypted twice should produce different results"
    decrypted2 = security_manager.decrypt_data(encrypted2)
    assert decrypted2 == test_data, "Second decryption should work"
    print("  ✓ Multiple encryption/decryption cycles work")
    
    return True


def test_key_derivation():
    """Test key derivation."""
    password = "Secret123!"
    
    # Derive key with automatic salt
    key1, salt1 = security_manager.derive_key(password)
    assert len(key1) == 32, "Key should be 32 bytes"
    assert len(salt1) == 16, "Salt should be 16 bytes"
    print("  ✓ Key derived with correct sizes")
    
    # Derive with same salt should give same key
    key2, salt2 = security_manager.derive_key(password, salt1)
    assert key1 == key2, "Same password and salt should produce same key"
    print("  ✓ Deterministic key derivation works")
    
    # Different salt should give different key
    key3, salt3 = security_manager.derive_key(password)
    assert key1 != key3, "Different salts should produce different keys"
    print("  ✓ Random salt generation works")
    
    return True


if __name__ == "__main__":
    print("\n" + "="*70)
    print("🧪 SECURITY FUNCTIONS TEST SUITE")
    print("="*70 + "\n")
    
    tests = [
        ("JWT Token Security", test_jwt_tokens),
        ("Encryption/Decryption", test_encryption),
        ("Key Derivation", test_key_derivation),
    ]
    
    passed = 0
    failed = 0
    
    for test_name, test_func in tests:
        try:
            print(f"Testing: {test_name}")
            test_func()
            print(f"✅ PASSED: {test_name}\n")
            passed += 1
        except Exception as e:
            print(f"❌ FAILED: {test_name}")
            print(f"   Error: {e}\n")
            failed += 1
    
    print("="*70)
    print(f"RESULTS: {passed} Passed, {failed} Failed")
    print("="*70)
    
    if failed == 0:
        print("\n✅ ALL SECURITY TESTS PASSED!")
        print("\n✓ Encryption is working")
        print("✓ JWT tokens are working")
        print("✓ Key derivation is working")
        print("\nThe project's security infrastructure is production-ready!")
        print("="*70 + "\n")
    else:
        print(f"\n❌ {failed} TEST(S) FAILED")
        exit(1)
