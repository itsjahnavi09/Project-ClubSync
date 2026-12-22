
from datetime import timedelta

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from django.core.exceptions import PermissionDenied
from django.contrib import messages
from django.utils import timezone

from .models import ActivityLog, SecurityAlert
from .ml import scan_activity, MODEL_PATH


def is_security_admin(user):
    return user.is_superuser or user.role == 'ADMIN'


@login_required
def security_dashboard(request):
    if not is_security_admin(request.user):
        raise PermissionDenied

    alerts = SecurityAlert.objects.all()[:50]
    logs = ActivityLog.objects.all()[:50]

    since = timezone.now() - timedelta(days=1)

    failed_logins = ActivityLog.objects.filter(
        event_type='LOGIN_FAILED',
        timestamp__gte=since
    ).count()

    denied_access = ActivityLog.objects.filter(
        event_type='ACCESS_DENIED',
        timestamp__gte=since
    ).count()

    open_alerts = SecurityAlert.objects.filter(
        reviewed=False
    ).count()

    return render(request, 'monitoring/dashboard.html', {
        'alerts': alerts,
        'logs': logs,
        'failed_logins': failed_logins,
        'denied_access': denied_access,
        'open_alerts': open_alerts,
        'model_ready': MODEL_PATH.exists()
    })


@login_required
@require_POST
def run_security_scan(request):
    if not is_security_admin(request.user):
        raise PermissionDenied

    result = scan_activity()

    if result is None:
        messages.error(
            request,
            'Train the ML model before running a scan.'
        )
    else:
        new_alerts, detected = result

        messages.success(
            request,
            f'Scan complete. {detected} suspicious activity '
            f'patterns detected; {new_alerts} new alerts.'
        )

    return redirect('security_dashboard')


@login_required
@require_POST
def review_alert(request, pk):
    if not is_security_admin(request.user):
        raise PermissionDenied

    alert = get_object_or_404(SecurityAlert, pk=pk)
    alert.reviewed = True
    alert.save(update_fields=['reviewed'])

    messages.success(request, 'Alert marked as reviewed.')
    return redirect('security_dashboard')

