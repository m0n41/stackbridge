from django.utils import timezone
from rest_framework import status
from rest_framework.exceptions import NotAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.access.decorators import require_permission
from apps.accounts.serializers import (
    LoginSerializer,
    RegisterSerializer,
    UpdateProfileSerializer,
    UserProfileSerializer,
)
from apps.accounts.services.sessions import (
    create_session,
    revoke_all_sessions,
    revoke_session,
)
from apps.accounts.services.tokens import encode_access_token


class RegisterView(APIView):
    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        return Response(
            {"id": user.id, "email": user.email},
            status=status.HTTP_201_CREATED,
        )


class LoginView(APIView):
    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.validated_data["user"]

        session = create_session(user, request)
        token = encode_access_token(user.id, session.id)

        return Response({
            "access_token": token,
            "expires_at": session.expires_at.isoformat(),
        })


class MeView(APIView):
    @require_permission(element="users", action="read")
    def get(self, request):
        serializer = UserProfileSerializer(request.auth_user)
        return Response(serializer.data)

    @require_permission(element="users", action="update")
    def patch(self, request):
        serializer = UpdateProfileSerializer(request.auth_user, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(UserProfileSerializer(request.auth_user).data)

    @require_permission(element="users", action="delete")
    def delete(self, request):
        user = request.auth_user
        user.is_active = False
        user.deleted_at = timezone.now()
        user.save()
        revoke_all_sessions(user)
        return Response(status=204)


class LogoutView(APIView):
    def post(self, request):
        if request.auth_session is None:
            raise NotAuthenticated()
        revoke_session(request.auth_session)
        return Response(status=204)
