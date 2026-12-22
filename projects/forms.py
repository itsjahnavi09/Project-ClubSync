
from django import forms
from django.contrib.auth import get_user_model

from clubs.models import MemberProfile
from .models import Project, Task

User = get_user_model()


class ProjectForm(forms.ModelForm):

    class Meta:
        model = Project
        fields = [
            'title', 'description', 'start_date',
            'deadline', 'status', 'members'
        ]

        widgets = {
            'start_date': forms.DateInput(
                attrs={'type': 'date'},
                format='%Y-%m-%d'
            ),
            'deadline': forms.DateInput(
                attrs={'type': 'date'},
                format='%Y-%m-%d'
            ),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        member_ids = MemberProfile.objects.filter(
            is_active=True,
            user__is_active=True
        ).values_list('user_id', flat=True)

        self.fields['members'].queryset = User.objects.filter(
            id__in=member_ids
        )

        for field in self.fields.values():
            field.widget.attrs['class'] = 'form-control'

    def clean(self):
        data = super().clean()

        start = data.get('start_date')
        deadline = data.get('deadline')

        if start and deadline and deadline < start:
            self.add_error(
                'deadline',
                'Deadline cannot be before the start date.'
            )

        return data


class TaskForm(forms.ModelForm):

    class Meta:
        model = Task
        fields = [
            'title', 'description', 'assigned_to', 'deadline'
        ]

        widgets = {
            'deadline': forms.DateInput(
                attrs={'type': 'date'},
                format='%Y-%m-%d'
            ),
        }

    def __init__(self, *args, project, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields['assigned_to'].queryset = (
            project.members.filter(is_active=True)
        )

        for field in self.fields.values():
            field.widget.attrs['class'] = 'form-control'
