
from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.utils import timezone

from clubs.models import MemberProfile
from events.models import Event, EventDay, ClubAttendance
from projects.models import Project, Task
from inventory.models import Equipment, BorrowRequest


@login_required
def reports_dashboard(request):

    if not (
        request.user.is_superuser
        or request.user.role in ['ADMIN', 'COORDINATOR']
    ):
        raise PermissionDenied

    total_members = MemberProfile.objects.filter(
        is_active=True
    ).count()

    total_events = Event.objects.count()

    ongoing_projects = Project.objects.filter(
        status='ONGOING'
    ).count()

    completed_projects = Project.objects.filter(
        status='COMPLETED'
    ).count()

    total_tasks = Task.objects.count()

    completed_tasks = Task.objects.filter(
        status='COMPLETED'
    ).count()

    borrowed_equipment = BorrowRequest.objects.filter(
        status='APPROVED'
    ).count()

    overdue_equipment = BorrowRequest.objects.filter(
        status='APPROVED',
        due_date__lt=timezone.localdate()
    ).count()

    equipment = list(Equipment.objects.all())

    low_stock_items = [
        item for item in equipment
        if item.is_low_stock
    ]

    attendance_summary = []

    event_days = EventDay.objects.select_related(
        'event'
    ).order_by('-date')[:10]

    for day in event_days:

        attendance = ClubAttendance.objects.filter(
            day=day
        )

        total = attendance.count()

        present = attendance.filter(
            status='PRESENT'
        ).count()

        percentage = round(
            present / total * 100
        ) if total else 0

        attendance_summary.append({
            'event': day.event.title,
            'date': day.date,
            'present': present,
            'total': total,
            'percentage': percentage
        })

    context = {
        'total_members': total_members,
        'total_events': total_events,
        'ongoing_projects': ongoing_projects,
        'completed_projects': completed_projects,
        'total_tasks': total_tasks,
        'completed_tasks': completed_tasks,
        'borrowed_equipment': borrowed_equipment,
        'overdue_equipment': overdue_equipment,
        'low_stock_items': low_stock_items,
        'attendance_summary': attendance_summary
    }

    return render(
        request,
        'reports/dashboard.html',
        context
    )

