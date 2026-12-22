
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied

from .models import MemberProfile
from .forms import MemberProfileForm


@login_required
def add_member(request):

    if request.user.role != 'ADMIN' and not request.user.is_superuser:
        raise PermissionDenied

    if request.method == 'POST':
        form = MemberProfileForm(request.POST)

        if form.is_valid():
            form.save()
            return redirect('members')

    else:
        form = MemberProfileForm()

    return render(request, 'clubs/member_form.html', {
        'form': form,
        'title': 'Add μcr Member'
    })


@login_required
def edit_member(request, pk):

    if request.user.role not in ['ADMIN', 'COORDINATOR'] and not request.user.is_superuser:
               raise PermissionDenied

    member = get_object_or_404(MemberProfile, pk=pk)

    if request.method == 'POST':
        form = MemberProfileForm(request.POST, instance=member)

        if form.is_valid():
            form.save()
            return redirect('members')

    else:
        form = MemberProfileForm(instance=member)

    return render(request, 'clubs/member_form.html', {
        'form': form,
        'title': 'Edit μcr Member'
    })

