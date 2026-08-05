from apps.accounts.models import User
from apps.accounts.services.sessions import get_active_session
from apps.accounts.services.tokens import decode_access_token


class AuthenticationMiddleware:
    """Читает Bearer-токен из заголовка и, если всё сходится, кладёт пользователя в request.auth_user."""
    
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        request.auth_user = None
        request.auth_session = None

        header = request.headers.get("Authorization", "")
        if header.startswith("Bearer "):
            token = header[len("Bearer "):]
            payload = decode_access_token(token)
            if payload is not None:
                session = get_active_session(payload["jti"])
                if session is not None:
                    user = User.objects.filter(
                        id=int(payload["sub"]), is_active=True
                    ).first()
                    if user is not None:
                        request.auth_user = user
                        request.auth_session = session

        return self.get_response(request)