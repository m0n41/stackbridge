from datetime import timedelta

from django.conf import settings
from django.utils import timezone

from apps.accounts.models import Session


def create_session(user, request):
    expires_at = timezone.now() + timedelta(minutes=settings.JWT_ACCESS_TTL_MINUTES)
    return Session.objects.create(
        user=user,
        expires_at=expires_at,
        user_agent=request.META.get("HTTP_USER_AGENT", ""),
        ip=request.META.get("REMOTE_ADDR"),
    )


def get_active_session(session_id):
    session = Session.objects.filter(id=session_id).first()
    if session is None:
        return None
    if session.revoked_at is not None:
        return None
    if session.expires_at <= timezone.now():
        return None
    return session


def revoke_session(session):
    session.revoked_at = timezone.now()
    session.save()


def revoke_all_sessions(user):
    user.sessions.filter(revoked_at__isnull=True).update(revoked_at=timezone.now())
