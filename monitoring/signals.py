
from django.contrib.auth.signals import (
    user_logged_in,
    user_login_failed
)
from django.dispatch import receiver

from .models import ActivityLog


@receiver(user_logged_in)
def record_login(sender, request, user, **kwargs):
    ActivityLog.objects.create(
        user=user,
        username=user.username,
        event_type='LOGIN_SUCCESS',
        action_name='Login'
    )


@receiver(user_login_failed)
def record_failed_login(sender, credentials, **kwargs):
    username = str(
        credentials.get('username') or ''
    ).strip()[:150]

    if username:
        ActivityLog.objects.create(
            username=username,
            event_type='LOGIN_FAILED',
            action_name='Failed login'
        )
