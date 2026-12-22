

from django.db import models
from django.conf import settings


class MemberProfile(models.Model):

    DEPARTMENT_CHOICES = [
        ('MANAGEMENT', 'Management'),
        ('CREATIVE', 'Creative'),
        ('TECHNICAL', 'Technical'),
        ('DIGITAL', 'Digital'),
        ('CINEMATOGRAPHY', 'Cinematography'),
        ('MARKETING', 'Marketing'),
        ('OTHER', 'Other'),
    ]

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE
    )

    domain = models.CharField(max_length=100)

    skills = models.CharField(
        max_length=200,
        blank=True
    )

    designation = models.CharField(
        max_length=100,
        default='Member'
    )

    is_active = models.BooleanField(default=True)

    enrollment_number = models.CharField(
        max_length=20,
        unique=True,
        null=True,
        blank=True
    )

    department = models.CharField(
        max_length=20,
        choices=DEPARTMENT_CHOICES,
        default='OTHER'
    )

    def __str__(self):
        return self.user.username
