
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.http import HttpResponseBadRequest
from django.views.decorators.http import require_POST
from django.urls import reverse

from .models import Project, Task
from .forms import ProjectForm, TaskForm


def can_manage(user):
    return user.is_superuser or user.role in ['ADMIN', 'COORDINATOR']


@login_required
def project_list(request):

    if can_manage(request.user):
        projects = Project.objects.all()
    else:
        projects = Project.objects.filter(
            members=request.user
        )

    my_tasks = Task.objects.filter(
        assigned_to=request.user,
        project__in=projects
    ).select_related('project')

    return render(request, 'projects/project_list.html', {
        'projects': projects,
        'my_tasks': my_tasks,
        'can_manage': can_manage(request.user)
    })


@login_required
def create_project(request):

    if not can_manage(request.user):
        raise PermissionDenied

    if request.method == 'POST':
        form = ProjectForm(request.POST)

        if form.is_valid():
            project = form.save()
            return redirect('project_detail', pk=project.id)
    else:
        form = ProjectForm()

    return render(request, 'projects/form.html', {
        'form': form,
        'title': 'Create μcr Project',
        'back_url': reverse('project_list')
    })


@login_required
def project_detail(request, pk):

    if can_manage(request.user):
        project = get_object_or_404(Project, pk=pk)
    else:
        project = get_object_or_404(
            Project,
            pk=pk,
            members=request.user
        )

    tasks = project.tasks.select_related(
        'assigned_to'
    ).order_by('deadline')

    total = tasks.count()
    completed = tasks.filter(status='COMPLETED').count()

    progress = round(
        completed / total * 100
    ) if total else 0


    task_list = list(tasks)
    contributions = []

    for member in project.members.all():
        assigned_tasks = [
            task for task in task_list
            if task.assigned_to_id == member.id
        ]

        completed_tasks = sum(
            task.status == 'COMPLETED'
            for task in assigned_tasks
        )

        total_tasks = len(assigned_tasks)

        percentage = round(
            completed_tasks / total_tasks * 100
        ) if total_tasks else 0

        contributions.append({
            'member': member,
            'total': total_tasks,
            'completed': completed_tasks,
            'percentage': percentage
        })


    return render(request, 'projects/project_detail.html', {
        'project': project,
        'tasks': tasks,
        'progress': progress,
        'can_manage': can_manage(request.user),
        'contributions': contributions

    })


@login_required
def add_task(request, pk):

    if not can_manage(request.user):
        raise PermissionDenied

    project = get_object_or_404(Project, pk=pk)

    if request.method == 'POST':
        form = TaskForm(request.POST, project=project)

        if form.is_valid():
            task = form.save(commit=False)
            task.project = project
            task.save()

            return redirect('project_detail', pk=pk)

    else:
        form = TaskForm(project=project)

    return render(request, 'projects/form.html', {
        'form': form,
        'title': 'Add Task',
        'back_url': reverse('project_detail', args=[pk])
    })


@login_required
@require_POST
def update_task_status(request, task_id):

    task = get_object_or_404(Task, pk=task_id)

    if not can_manage(request.user):
        if (
            task.assigned_to_id != request.user.id
            or not task.project.members.filter(
                pk=request.user.id
            ).exists()
        ):
            raise PermissionDenied

    status = request.POST.get('status')

    if status not in ['PENDING', 'IN_PROGRESS', 'COMPLETED']:
        return HttpResponseBadRequest('Invalid status')

    task.status = status
    task.save(update_fields=['status'])

    return redirect('project_detail', pk=task.project_id)


@login_required
def edit_project(request, pk):
    if not can_manage(request.user):
        raise PermissionDenied

    project = get_object_or_404(Project, pk=pk)

    if request.method == 'POST':
        form = ProjectForm(request.POST, instance=project)

        if form.is_valid():
            members = form.cleaned_data['members']

            if project.tasks.exclude(
                assigned_to__in=members
            ).exists():
                form.add_error(
                    'members',
                    'Reassign tasks before removing team members.'
                )
            else:
                form.save()
                return redirect('project_detail', pk=pk)
    else:
        form = ProjectForm(instance=project)

    return render(request, 'projects/form.html', {
        'form': form,
        'title': 'Edit μcr Project',
        'back_url': reverse('project_detail', args=[pk])
    })


@login_required
def edit_task(request, task_id):
    if not can_manage(request.user):
        raise PermissionDenied

    task = get_object_or_404(Task, pk=task_id)

    if request.method == 'POST':
        form = TaskForm(
            request.POST,
            instance=task,
            project=task.project
        )

        if form.is_valid():
            form.save()
            return redirect('project_detail', pk=task.project_id)
    else:
        form = TaskForm(
            instance=task,
            project=task.project
        )

    return render(request, 'projects/form.html', {
        'form': form,
        'title': 'Edit Task',
        'back_url': reverse(
            'project_detail',
            args=[task.project_id]
        )
    })

