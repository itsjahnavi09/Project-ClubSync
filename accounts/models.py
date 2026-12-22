
from django.db import models
from django.contrib.auth.models import AbstractUser

class User(AbstractUser):

    ROLE_CHOICES = [
        ('ADMIN', 'Administrator'),
        ('COORDINATOR', 'Coordinator'),
        ('MEMBER', 'Member'),
    ]

    role = models.CharField(
        max_length=20,
        choices=ROLE_CHOICES,
        default='MEMBER'
    )

    def __str__(self):
        return self.username

