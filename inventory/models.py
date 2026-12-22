
from django.db import models
from django.conf import settings
from django.db.models import Sum
from django.core.validators import MinValueValidator
from django.utils import timezone

from projects.models import Project


class Equipment(models.Model):
    CATEGORY_CHOICES = [
        ('BOARD', 'Microcontroller Board'),
        ('SENSOR', 'Sensor'),
        ('MOTOR', 'Motor'),
        ('TOOL', 'Tool'),
        ('OTHER', 'Other'),
    ]

    name = models.CharField(max_length=100, unique=True)

    category = models.CharField(
        max_length=20,
        choices=CATEGORY_CHOICES
    )

    description = models.TextField(blank=True)

    total_quantity = models.PositiveIntegerField(
        validators=[MinValueValidator(1)]
    )

    low_stock_level = models.PositiveIntegerField(default=2)

    @property
    def available_quantity(self):
        borrowed = self.borrow_requests.filter(
            status='APPROVED'
        ).aggregate(total=Sum('quantity'))['total'] or 0

        return self.total_quantity - borrowed

    @property
    def is_low_stock(self):
        return self.available_quantity <= self.low_stock_level

    def __str__(self):
        return self.name


class BorrowRequest(models.Model):
    STATUS_CHOICES = [
        ('PENDING', 'Pending'),
        ('APPROVED', 'Approved / Issued'),
        ('REJECTED', 'Rejected'),
        ('RETURNED', 'Returned'),
    ]

    equipment = models.ForeignKey(
        Equipment,
        on_delete=models.PROTECT,
        related_name='borrow_requests'
    )

    member = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='equipment_requests'
    )

    project = models.ForeignKey(
        Project,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )

    quantity = models.PositiveIntegerField(
        validators=[MinValueValidator(1)]
    )

    purpose = models.TextField()
    due_date = models.DateField()

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='PENDING'
    )

    requested_at = models.DateTimeField(auto_now_add=True)

    processed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='processed_equipment_requests'
    )

    returned_at = models.DateTimeField(
        null=True,
        blank=True
    )

    @property
    def is_overdue(self):
        return (
            self.status == 'APPROVED'
            and self.due_date < timezone.localdate()
        )

    def __str__(self):
        return f"{self.member.username} - {self.equipment.name}"
