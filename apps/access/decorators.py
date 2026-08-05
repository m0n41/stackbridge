from functools import wraps

from rest_framework.exceptions import APIException, PermissionDenied

from apps.access.engine import check_access


# DRF NotAuthenticated даёт 403, если нет authentication_classes. Пишем свой.
class Unauthenticated(APIException):
    status_code = 401
    default_detail = "Authentication credentials were not provided."
    default_code = "not_authenticated"


def require_permission(element, action):
    def decorator(view_func):
        @wraps(view_func)
        def wrapper(self, request, *args, **kwargs):
            if request.auth_user is None:
                raise Unauthenticated()

            allowed = check_access(
                role_id=request.auth_user.role_id,
                element_code=element,
                action=action,
                is_owner=None,
            )
            if not allowed:
                raise PermissionDenied()
            return view_func(self, request, *args, **kwargs)
        return wrapper
    return decorator
