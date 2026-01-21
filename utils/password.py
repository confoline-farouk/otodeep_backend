import base64


def hash_password(password: str) -> str:
    """
    Encode a password to Base64 for storage.
    
    Args:
        password: Plain text password to encode
        
    Returns:
        Base64 encoded password as a string
    """
    return base64.b64encode(password.encode('utf-8')).decode('utf-8')


def verify_password(plain_password: str, base64_encoded_password: str) -> bool:
    """
    Verify a plain password against a Base64 encoded password.
    
    Args:
        plain_password: Plain text password to verify
        base64_encoded_password: Base64 encoded password to compare against
        
    Returns:
        True if password matches, False otherwise
    """
    try:
        # Decode from Base64
        decoded_password = base64.b64decode(base64_encoded_password.encode('utf-8')).decode('utf-8')
        return plain_password == decoded_password
    except Exception:
        return False
