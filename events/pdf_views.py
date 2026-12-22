
import re
from datetime import date

import csv
from django.http import HttpResponse


from pypdf import PdfReader
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db import transaction
from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse

from clubs.models import MemberProfile
from .models import Event, EventDay, ClubAttendance


def normalize(text):
    return re.sub(r'[^a-z0-9]+', ' ', text.lower()).strip()


def match_students(pdf_text, profiles):
    enrollment_index = {}
    name_index = {}

    for profile in profiles:
        user = profile.user

        if profile.enrollment_number:
            enrollment_index[
                normalize(profile.enrollment_number)
            ] = user.id

        for name in [user.username, user.get_full_name()]:
            if name.strip():
                key = normalize(name)
                name_index.setdefault(key, set()).add(user.id)

    present = set()
    unmatched = []

    for line in pdf_text.splitlines():
        line = line.strip()

        if not line or len(line) > 200:
            continue

        line = re.sub(r'^\d{1,3}\s*[.)-]?\s+', '', line)

        tokens = re.findall(r'[A-Za-z0-9]+', line)

        matches = {
            enrollment_index[token.lower()]
            for token in tokens
            if token.lower() in enrollment_index
        }

        if not matches:
            matches = name_index.get(normalize(line), set())

        if len(matches) == 1:
            present.update(matches)
        else:
            unmatched.append(line)

    return present, unmatched


@login_required
def pdf_attendance(request, pk):
    if not (
        request.user.is_superuser
        or request.user.role in ['ADMIN', 'COORDINATOR']
    ):
        raise PermissionDenied

    event = get_object_or_404(Event, pk=pk)

    profiles = list(
        MemberProfile.objects.filter(
            is_active=True,
            user__is_active=True,
            user__role__in=['MEMBER', 'COORDINATOR']
        ).exclude(
            user__is_superuser=True
        ).select_related('user').order_by('user__username')
    )

    preview = None

    if request.method == 'POST':
        action = request.POST.get('action')

        
        if action == 'manual_update':

            day_id = request.POST.get('day_id')
            profile_id = request.POST.get('profile_id')
            status = request.POST.get('status')

            day = get_object_or_404(
                EventDay,
                id=day_id,
                event=event
            )

            profile = get_object_or_404(
                MemberProfile,
                id=profile_id,
                is_active=True
            )

            if status not in ['PRESENT', 'ABSENT', 'NOT_MARKED']:
                messages.error(request, 'Invalid status')
                return redirect('pdf_attendance', pk=pk)

            ClubAttendance.objects.update_or_create(
                day=day,
                member=profile.user,
                defaults={'status': status}
            )

            messages.success(
                request,
                f'{profile.user.username} marked {status} '
                f'for {day.date}'
            )

            return redirect(
                f"{reverse('pdf_attendance', args=[pk])}"
                f"?day={day.id}"
            )



        if action == 'add_day':
            try:
                event_date = date.fromisoformat(
                    request.POST.get('date', '')
                )
            except ValueError:
                messages.error(request, 'Invalid date.')
            else:
                day, created = EventDay.objects.get_or_create(
                    event=event,
                    date=event_date
                )
                messages.success(request, 'Event day added.')

            return redirect('pdf_attendance', pk=pk)

        if action == 'preview':
            day = get_object_or_404(
                EventDay,
                pk=request.POST.get('day_id'),
                event=event
            )

            uploaded = request.FILES.get('attendance_pdf')

            if not uploaded:
                messages.error(request, 'Please select a PDF.')
            elif uploaded.size > 5 * 1024 * 1024:
                messages.error(request, 'PDF must be under 5 MB.')
            elif not uploaded.name.lower().endswith('.pdf'):
                messages.error(request, 'Only PDF files are allowed.')
            else:
                try:
                    if uploaded.read(5) != b'%PDF-':
                        raise ValueError('Not a valid PDF')

                    uploaded.seek(0)
                    reader = PdfReader(uploaded)

                    if len(reader.pages) > 20:
                        raise ValueError('Maximum 20 pages allowed')

                    text = '\n'.join(
                        page.extract_text() or ''
                        for page in reader.pages
                    )

                except Exception:
                    messages.error(
                        request,
                        'Could not read this PDF. Use a text-based PDF.'
                    )
                else:
                    if not text.strip():
                        messages.error(
                            request,
                            'No readable text found in the PDF.'
                        )
                    else:
                        present_ids, unmatched = match_students(
                            text, profiles
                        )

                        if not present_ids:
                            messages.error(
                                request,
                                'No students matched. Nothing was saved.'
                            )
                        else:
                            request.session['pending_attendance'] = {
                                'event_id': event.id,
                                'day_id': day.id,
                                'present_ids': list(present_ids)
                            }

                            preview = {
                                'day': day,
                                'present': [
                                    p for p in profiles
                                    if p.user_id in present_ids
                                ],
                                'absent_count': len(profiles) - len(present_ids),
                                'unmatched': unmatched[:30],
                                'unmatched_count': len(unmatched)
                            }

        elif action == 'confirm':
            pending = request.session.get('pending_attendance')

            if not pending or pending['event_id'] != event.id:
                messages.error(request, 'Preview the PDF first.')
                return redirect('pdf_attendance', pk=pk)

            day = get_object_or_404(
                EventDay,
                pk=pending['day_id'],
                event=event
            )

            present_ids = set(pending['present_ids'])

            with transaction.atomic():
                for profile in profiles:
                    status = (
                        'PRESENT'
                        if profile.user_id in present_ids
                        else 'ABSENT'
                    )

                    ClubAttendance.objects.update_or_create(
                        day=day,
                        member=profile.user,
                        defaults={'status': status}
                    )

            del request.session['pending_attendance']

            messages.success(
                request,
                'Attendance saved successfully.'
            )

            return redirect(
                f"{reverse('pdf_attendance', args=[pk])}"
                f"?day={day.id}"
            )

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

    attendance_records = ClubAttendance.objects.filter(
        day__event=event
    )

    attendance_map = {
        (record.day_id, record.member_id): record.status
        for record in attendance_records
    }

    selected_department = request.GET.get('department', '')
    departments = MemberProfile.DEPARTMENT_CHOICES

    if selected_department not in dict(departments):
        selected_department = ''

    rows = []

    for profile in profiles:
        if (
            selected_department
            and profile.department != selected_department
        ):
            continue

        statuses = [
            attendance_map.get(
                (day.id, profile.user_id),
                'NOT_MARKED'
            )
            for day in days
        ]

        rows.append({
            'profile': profile,
            'statuses': statuses,
            'total_present': statuses.count('PRESENT')
        })

    return render(request, 'events/pdf_attendance.html', {
        'event': event,
        'days': days,
        'selected_day': selected_day,
        'departments': departments,
        'selected_department': selected_department,
        'rows': rows,
        'preview': preview,
        'total_members': len(profiles),
        'profiles': profiles,
    })

@login_required
def export_attendance_csv(request, pk):

    if not (
        request.user.is_superuser
        or request.user.role in ['ADMIN', 'COORDINATOR']
    ):
        raise PermissionDenied

    event = get_object_or_404(Event, pk=pk)

    days = list(
        EventDay.objects.filter(event=event).order_by('date')
    )

    profiles = MemberProfile.objects.filter(
        is_active=True,
        user__is_active=True,
        user__role__in=['MEMBER', 'COORDINATOR']
    ).exclude(
        user__is_superuser=True
    ).select_related('user').order_by('user__username')

    department = request.GET.get('department', '')

    if department in dict(MemberProfile.DEPARTMENT_CHOICES):
        profiles = profiles.filter(department=department)

    records = {
        (a.day_id, a.member_id): a.status
        for a in ClubAttendance.objects.filter(
            day__event=event
        )
    }

    response = HttpResponse(
        content_type='text/csv; charset=utf-8'
    )

    response['Content-Disposition'] = (
        f'attachment; filename="mucr_event_{event.id}_attendance.csv"'
    )

    response.write('\ufeff')
    writer = csv.writer(response)

    headings = [
        'Student Name',
        'Enrollment Number',
        'Department'
    ]

    headings += [
        day.date.strftime('%d-%m-%Y')
        for day in days
    ]

    headings += ['Total Present', 'Total Absent']

    writer.writerow(headings)

    for profile in profiles:
        statuses = [
            records.get(
                (day.id, profile.user_id),
                'NOT_MARKED'
            )
            for day in days
        ]

        row = [
            profile.user.get_full_name()
            or profile.user.username,
            profile.enrollment_number or '',
            profile.get_department_display()
        ]

        row += [
            'Present' if s == 'PRESENT'
            else 'Absent' if s == 'ABSENT'
            else 'Not Marked'
            for s in statuses
        ]

        row += [
            statuses.count('PRESENT'),
            statuses.count('ABSENT')
        ]

        writer.writerow(row)

    return response

