
from django.db import models
from django.conf import settings


class ActivityLog(models.Model):
    EVENT_TYPES = [
        ('LOGIN_SUCCESS', 'Successful Login'),
        ('LOGIN_FAILED', 'Failed Login'),
        ('ACCESS_DENIED', 'Unauthorized Access'),
        ('ACTION', 'User Action'),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )

    username = models.CharField(max_length=150)

    event_type = models.CharField(
        max_length=20,
        choices=EVENT_TYPES
    )

    action_name = models.CharField(
        max_length=100,
        blank=True
    )

    timestamp = models.DateTimeField(
        auto_now_add=True,
        db_index=True
    )

    class Meta:
        ordering = ['-timestamp']

    def __str__(self):
        return f"{self.username} - {self.event_type}"


class SecurityAlert(models.Model):
    username = models.CharField(max_length=150)
    window_start = models.DateTimeField()

    reason = models.CharField(max_length=100)

    failed_logins = models.PositiveIntegerField(default=0)
    denied_access = models.PositiveIntegerField(default=0)
    actions = models.PositiveIntegerField(default=0)

    anomaly_score = models.FloatField(default=0)

    reviewed = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        constraints = [
            models.UniqueConstraint(
                fields=['username', 'window_start'],
                name='unique_security_alert_window'
            )
        ]

    def __str__(self):
        return f"Alert: {self.username}"

