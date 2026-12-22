
from django import forms
from .models import Event


class EventForm(forms.ModelForm):
    class Meta:
        model = Event
        fields = [
            'title',
            'description',
            'event_date',
            'venue'
        ]

        widgets = {
            'event_date': forms.DateTimeInput(
                attrs={'type': 'datetime-local'},
                format='%Y-%m-%dT%H:%M'
            )
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields['event_date'].input_formats = [
            '%Y-%m-%dT%H:%M'
        ]

        for field in self.fields.values():
            field.widget.attrs['class'] = 'form-control'
