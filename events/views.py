
import re
from datetime import date

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.exceptions import PermissionDenied
from django.http import HttpResponseBadRequest
from django.urls import reverse
from django.views.decorators.http import require_POST

from clubs.models import MemberProfile
from .models import (
    Event,
    EventParticipation,
    EventDay,
    VolunteerAttendance
)
from .forms import EventForm



def can_manage(user):
    return user.is_superuser or user.role in ['ADMIN', 'COORDINATOR']


@login_required
def event_list(request):
    events = Event.objects.order_by('event_date')

    joined_ids = set(
        EventParticipation.objects.filter(
            member=request.user
        ).values_list('event_id', flat=True)
    )

    has_profile = MemberProfile.objects.filter(
        user=request.user,
        is_active=True
    ).exists()

    return render(request, 'events/event_list.html', {
        'events': events,
        'joined_ids': joined_ids,
        'has_profile': has_profile,
        'can_manage': can_manage(request.user)
    })


@login_required
def create_event(request):
    if not can_manage(request.user):
        raise PermissionDenied

    if request.method == 'POST':
        form = EventForm(request.POST)

        if form.is_valid():
            form.save()
            return redirect('event_list')
    else:
        form = EventForm()

    return render(request, 'events/event_form.html', {
        'form': form
    })


@login_required
@require_POST
def join_event(request, pk):
    if not MemberProfile.objects.filter(
        user=request.user,
        is_active=True
    ).exists():
        raise PermissionDenied

    event = get_object_or_404(Event, pk=pk)

    EventParticipation.objects.get_or_create(
        event=event,
        member=request.user
    )

    return redirect('event_list')




@login_required
def manage_attendance(request, pk):
    if not can_manage(request.user):
        raise PermissionDenied

    event = get_object_or_404(Event, pk=pk)
    departments = EventParticipation.DEPARTMENT_CHOICES
    valid_departments = dict(departments)

    if request.method == 'POST':
        action = request.POST.get('action')

        if action == 'add_day':
            try:
                new_date = date.fromisoformat(
                    request.POST.get('date', '')
                )
            except ValueError:
                messages.error(request, 'Enter a valid date.')
            else:
                day, created = EventDay.objects.get_or_create(
                    event=event,
                    date=new_date
                )
                if created:
                    messages.success(request, 'Event day added.')
                else:
                    messages.info(request, 'This day already exists.')

        elif action == 'add_volunteer':
            department = request.POST.get('department')

            if department not in valid_departments:
                return HttpResponseBadRequest('Invalid department')

            profile = get_object_or_404(
                MemberProfile,
                user_id=request.POST.get('user_id'),
                is_active=True,
                user__role='MEMBER',
                user__is_staff=False
            )

            p, created = EventParticipation.objects.get_or_create(
                event=event,
                member=profile.user
            )

            p.is_volunteer = True
            p.department = department
            p.save(update_fields=['is_volunteer', 'department'])

            messages.success(request, 'Volunteer assigned.')

        elif action == 'bulk_present':
            day = get_object_or_404(
                EventDay,
                pk=request.POST.get('day_id'),
                event=event
            )

            department = request.POST.get('department')

            if department not in valid_departments:
                return HttpResponseBadRequest('Invalid department')

            raw_list = request.POST.get('usernames', '')

            usernames = [
                name.strip()
                for name in re.split(r'[\n,;]+', raw_list)
                if name.strip()
            ]

            if not usernames:
                messages.error(request, 'Paste volunteer usernames.')

            elif len(usernames) > 300:
                messages.error(request, 'Maximum 300 names at a time.')

            else:
                marked = 0
                skipped = []
                seen = set()

                for username in usernames:
                    if username.lower() in seen:
                        continue

                    seen.add(username.lower())

                    matches = list(
                        MemberProfile.objects.filter(
                            user__username__iexact=username,
                            user__role='MEMBER',
                            user__is_staff=False,
                            is_active=True
                        ).select_related('user')[:2]
                    )

                    if len(matches) != 1:
                        skipped.append(username)
                        continue

                    profile = matches[0]

                    p, created = EventParticipation.objects.get_or_create(
                        event=event,
                        member=profile.user
                    )

                    p.is_volunteer = True
                    p.department = department
                    p.save(update_fields=['is_volunteer', 'department'])

                    VolunteerAttendance.objects.update_or_create(
                        day=day,
                        participation=p,
                        defaults={'status': 'PRESENT'}
                    )

                    marked += 1

                if marked:
                    messages.success(
                        request,
                        f'{marked} volunteers marked Present.'
                    )

                if skipped:
                    messages.warning(
                        request,
                        'Not found or ambiguous: ' +
                        ', '.join(skipped[:15])
                    )

            return redirect(
                f"{reverse('manage_attendance', args=[pk])}?day={day.pk}"
            )

        elif action == 'save_attendance':
            day = get_object_or_404(
                EventDay,
                pk=request.POST.get('day_id'),
                event=event
            )

            p = get_object_or_404(
                EventParticipation,
                pk=request.POST.get('participation_id'),
                event=event,
                is_volunteer=True
            )

            status = request.POST.get('attendance')
            department = request.POST.get('department')

            if status not in ['PRESENT', 'ABSENT', 'NOT_MARKED']:
                return HttpResponseBadRequest('Invalid attendance')

            if department not in valid_departments:
                return HttpResponseBadRequest('Invalid department')

            p.department = department
            p.save(update_fields=['department'])

            VolunteerAttendance.objects.update_or_create(
                day=day,
                participation=p,
                defaults={'status': status}
            )

            messages.success(request, 'Attendance saved.')

            return redirect(
                f"{reverse('manage_attendance', args=[pk])}?day={day.pk}"
            )

        else:
            return HttpResponseBadRequest('Invalid action')

        return redirect('manage_attendance', pk=pk)

    days = list(EventDay.objects.filter(event=event))

    selected_day = None
    if request.GET.get('day'):
        selected_day = get_object_or_404(
            EventDay,
            pk=request.GET['day'],
            event=event
        )
    elif days:
        selected_day = days[0]

    department_filter = request.GET.get('department', '')

    if department_filter not in valid_departments:
        department_filter = ''

    volunteers = EventParticipation.objects.filter(
        event=event,
        is_volunteer=True
    ).select_related('member').order_by(
        'department', 'member__username'
    )

    assigned_ids = volunteers.values_list('member_id', flat=True)

    available_members = MemberProfile.objects.filter(
        is_active=True,
        user__role='MEMBER',
        user__is_staff=False
    ).exclude(
        user_id__in=assigned_ids
    ).select_related('user')

    if department_filter:
        volunteers = volunteers.filter(
            department=department_filter
        )

    records = {
        (a.participation_id, a.day_id): a.status
        for a in VolunteerAttendance.objects.filter(
            day__event=event
        )
    }

    rows = []

    for p in volunteers:
        daily = [
            records.get((p.id, day.id), 'NOT_MARKED')
            for day in days
        ]

        current_status = 'NOT_MARKED'

        if selected_day:
            current_status = records.get(
                (p.id, selected_day.id),
                'NOT_MARKED'
            )

        rows.append({
            'participant': p,
            'daily': daily,
            'current_status': current_status,
            'total_present': daily.count('PRESENT')
        })

    return render(request, 'events/attendance.html', {
        'event': event,
        'days': days,
        'selected_day': selected_day,
        'departments': departments,
        'department_filter': department_filter,
        'available_members': available_members,
        'rows': rows,
        'attendance_choices': EventParticipation.ATTENDANCE_CHOICES
    })
