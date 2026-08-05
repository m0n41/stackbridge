import bcrypt

def check_password_length(raw):
    """Обрезка пароля до 72 байт для bcrypt."""
    
    if len(raw.encode("utf-8")) > 72:
        raise ValueError("Пароль слишком длинный для bcrypt (максимум 72 байта).")
    
    return raw

def hash_password(raw):
    """Хеширование пароля."""
    
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(check_password_length(raw).encode("utf-8"), salt)
    return hashed.decode("utf-8")

def verify_password(raw, hashed):
    """Проверка пароля."""
    
    try:
        raw = check_password_length(raw).encode("utf-8")
        hashed = hashed.encode("utf-8")
        
        return bcrypt.checkpw(raw, hashed)
    except (ValueError, TypeError, AttributeError):
        return False