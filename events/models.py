
from django.db import models
from django.conf import settings


class Event(models.Model):
    title = models.CharField(max_length=100)
    description = models.TextField()
    event_date = models.DateTimeField()
    venue = models.CharField(max_length=100)

    def __str__(self):
        return self.title


class EventParticipation(models.Model):
    ATTENDANCE_CHOICES = [
        ('NOT_MARKED', 'Not Marked'),
        ('PRESENT', 'Present'),
        ('ABSENT', 'Absent'),
    ]

    DEPARTMENT_CHOICES = [
        ('MANAGEMENT', 'Management'),
        ('CREATIVE', 'Creative'),
        ('TECHNICAL', 'Technical'),
        ('DIGITAL', 'Digital'),
        ('CINEMATOGRAPHY', 'Cinematography'),
        ('MARKETING', 'Marketing'),
        ('OTHER', 'Other'),
    ]

    event = models.ForeignKey(
        Event, on_delete=models.CASCADE
    )

    member = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE
    )

    is_volunteer = models.BooleanField(default=False)

    attendance = models.CharField(
        max_length=20,
        choices=ATTENDANCE_CHOICES,
        default='NOT_MARKED'
    )

    department = models.CharField(
        max_length=20,
        choices=DEPARTMENT_CHOICES,
        default='OTHER'
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['event', 'member'],
                name='unique_event_participation'
            )
        ]

    def __str__(self):
        return f"{self.member.username} - {self.event.title}"


class EventDay(models.Model):
    event = models.ForeignKey(
        Event,
        on_delete=models.CASCADE,
        related_name='days'
    )

    date = models.DateField()

    class Meta:
        ordering = ['date']
        constraints = [
            models.UniqueConstraint(
                fields=['event', 'date'],
                name='unique_event_day'
            )
        ]

    def __str__(self):
        return f"{self.event.title} - {self.date}"


class VolunteerAttendance(models.Model):
    day = models.ForeignKey(
        EventDay,
        on_delete=models.CASCADE
    )

    participation = models.ForeignKey(
        EventParticipation,
        on_delete=models.CASCADE
    )

    status = models.CharField(
        max_length=20,
        choices=EventParticipation.ATTENDANCE_CHOICES,
        default='NOT_MARKED'
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['day', 'participation'],
                name='unique_daily_volunteer_attendance'
            )
        ]



class ClubAttendance(models.Model):
    day = models.ForeignKey(
        EventDay,
        on_delete=models.CASCADE
    )

    member = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE
    )

    status = models.CharField(
        max_length=20,
        choices=[
            ('NOT_MARKED', 'Not Marked'),
            ('PRESENT', 'Present'),
            ('ABSENT', 'Absent'),
        ],
        default='NOT_MARKED'
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['day', 'member'],
                name='unique_club_daily_attendance'
            )
        ]
