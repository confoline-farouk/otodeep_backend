import secrets
import base64
import time


def generate_reset_token() -> str:
    """
    Generate a secure, URL-safe token for password reset.
    
    Returns:
        A secure random token string
    """
    return secrets.token_urlsafe(32)


def generate_reset_key_base64() -> str:
    """
    Generate a secure token and encode it in Base64.
    
    Returns:
        Base64 encoded reset key
    """
    token = secrets.token_urlsafe(32)
    return base64.b64encode(token.encode('utf-8')).decode('utf-8')


def get_unix_timestamp() -> int:
    """
    Get current Unix timestamp.
    
    Returns:
        Current time as Unix timestamp (seconds since epoch)
    """
    return int(time.time())


def get_token_expiry_unix(minutes: int = 15) -> int:
    """
    Calculate the expiration time for a token as Unix timestamp.
    
    Args:
        minutes: Number of minutes until expiration (default: 15)
        
    Returns:
        Unix timestamp representing the expiration time
    """
    return int(time.time()) + (minutes * 60)


def is_token_expired_unix(expires_at_unix: int) -> bool:
    """
    Check if a token has expired using Unix timestamp.
    
    Args:
        expires_at_unix: The expiration Unix timestamp
        
    Returns:
        True if token is expired, False otherwise
    """
    return time.time() > expires_at_unix
