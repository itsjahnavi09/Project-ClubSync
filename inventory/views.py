
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.exceptions import PermissionDenied
from django.http import HttpResponseBadRequest
from django.db import transaction
from django.utils import timezone
from django.views.decorators.http import require_POST

from clubs.models import MemberProfile
from .models import Equipment, BorrowRequest
from .forms import EquipmentForm, BorrowRequestForm


def can_manage(user):
    return user.is_superuser or user.role in [
        'ADMIN', 'COORDINATOR'
    ]



@login_required
def equipment_list(request):

    equipment = list(
        Equipment.objects.order_by('name')
    )

    requests = BorrowRequest.objects.select_related(
        'equipment', 'member', 'project'
    ).order_by('-requested_at')

    manager = can_manage(request.user)

    low_stock_items = []
    overdue_requests = []

    if manager:
        low_stock_items = [
            item for item in equipment
            if item.is_low_stock
        ]

        overdue_requests = BorrowRequest.objects.filter(
            status='APPROVED',
            due_date__lt=timezone.localdate()
        ).select_related('member', 'equipment')

    else:
        requests = requests.filter(member=request.user)

    return render(request, 'inventory/equipment_list.html', {
        'equipment': equipment,
        'requests': requests,
        'can_manage': manager,
        'can_request': MemberProfile.objects.filter(
            user=request.user,
            is_active=True
        ).exists(),
        'low_stock_items': low_stock_items,
        'overdue_requests': overdue_requests
    })


@login_required
def add_equipment(request):
    if not can_manage(request.user):
        raise PermissionDenied

    if request.method == 'POST':
        form = EquipmentForm(request.POST)

        if form.is_valid():
            form.save()
            messages.success(request, 'Equipment added.')
            return redirect('equipment_list')
    else:
        form = EquipmentForm()

    return render(request, 'inventory/form.html', {
        'form': form,
        'title': 'Add Equipment'
    })


@login_required
def request_equipment(request):
    if not MemberProfile.objects.filter(
        user=request.user,
        is_active=True
    ).exists():
        raise PermissionDenied

    if request.method == 'POST':
        form = BorrowRequestForm(
            request.POST,
            user=request.user
        )

        if form.is_valid():
            borrow = form.save(commit=False)
            borrow.member = request.user
            borrow.save()

            messages.success(
                request,
                'Equipment request submitted.'
            )

            return redirect('equipment_list')
    else:
        form = BorrowRequestForm(user=request.user)

    return render(request, 'inventory/form.html', {
        'form': form,
        'title': 'Request Equipment'
    })


@login_required
@require_POST
def manage_request(request, pk, action):
    if not can_manage(request.user):
        raise PermissionDenied

    if action not in ['approve', 'reject', 'return']:
        return HttpResponseBadRequest('Invalid action')

    with transaction.atomic():
        borrow = get_object_or_404(
            BorrowRequest.objects.select_for_update(),
            pk=pk
        )

        if action in ['approve', 'reject']:
            if borrow.status != 'PENDING':
                messages.error(
                    request, 'Request already processed.'
                )
                return redirect('equipment_list')

            if action == 'approve':
                equipment = Equipment.objects.select_for_update().get(
                    pk=borrow.equipment_id
                )

                if borrow.due_date < timezone.localdate():
                    messages.error(
                        request, 'Return date has passed.'
                    )
                    return redirect('equipment_list')

                if borrow.quantity > equipment.available_quantity:
                    messages.error(
                        request, 'Not enough stock available.'
                    )
                    return redirect('equipment_list')

                borrow.status = 'APPROVED'
            else:
                borrow.status = 'REJECTED'

            borrow.processed_by = request.user
            borrow.save()

        elif action == 'return':
            if borrow.status != 'APPROVED':
                messages.error(
                    request, 'Only issued items can be returned.'
                )
                return redirect('equipment_list')

            borrow.status = 'RETURNED'
            borrow.returned_at = timezone.now()
            borrow.save()

    messages.success(request, 'Request updated successfully.')
    return redirect('equipment_list')


@login_required
def edit_equipment(request, pk):

    if not can_manage(request.user):
        raise PermissionDenied

    equipment = get_object_or_404(Equipment, pk=pk)

    if request.method == 'POST':
        form = EquipmentForm(
            request.POST,
            instance=equipment
        )

        if form.is_valid():
            form.save()
            messages.success(request, 'Equipment updated.')
            return redirect('equipment_list')

    else:
        form = EquipmentForm(instance=equipment)

    return render(request, 'inventory/form.html', {
        'form': form,
        'title': 'Edit Equipment'
    })


