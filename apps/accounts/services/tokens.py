from django.conf import settings
import time
import jwt

def encode_access_token(user_id: int, session_id: int) -> str:
    """Создать JWT access token."""
    payload = {
        "sub": str(user_id),
        "jti": str(session_id),
        "iat": int(time.time()),
        "exp": int(time.time() + settings.JWT_ACCESS_TTL_MINUTES * 60),
    }
    return jwt.encode(payload, settings.JWT_SECRET, algorithm=settings.JWT_ALGORITHM)

def decode_access_token(token: str) -> dict | None:
    """Декодировать JWT access token."""
    try:
        payload = jwt.decode(token, settings.JWT_SECRET, algorithms=[settings.JWT_ALGORITHM])
        return payload
    except jwt.InvalidTokenError:
        return None
    