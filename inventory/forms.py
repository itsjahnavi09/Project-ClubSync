
from django import forms
from django.utils import timezone

from clubs.models import MemberProfile
from projects.models import Project
from .models import Equipment, BorrowRequest
from django.db.models import Sum


class EquipmentForm(forms.ModelForm):
    class Meta:
        model = Equipment
        fields = [
            'name', 'category', 'description',
            'total_quantity', 'low_stock_level'
        ]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        for field in self.fields.values():
            field.widget.attrs['class'] = 'form-control'
    
    def clean_total_quantity(self):
        quantity = self.cleaned_data['total_quantity']

        if self.instance.pk:
            borrowed = self.instance.borrow_requests.filter(
                status='APPROVED'
            ).aggregate(
                total=Sum('quantity')
            )['total'] or 0

            if quantity < borrowed:
                raise forms.ValidationError(
                    f'{borrowed} items are currently issued. '
                    'Total quantity cannot be lower.'
                )

        return quantity



class BorrowRequestForm(forms.ModelForm):
    class Meta:
        model = BorrowRequest
        fields = [
            'equipment', 'project', 'quantity',
            'purpose', 'due_date'
        ]

        widgets = {
            'due_date': forms.DateInput(
                attrs={'type': 'date'},
                format='%Y-%m-%d'
            )
        }

    def __init__(self, *args, user, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields['project'].queryset = (
            Project.objects.filter(members=user)
        )

        self.fields['due_date'].input_formats = [
            '%Y-%m-%d'
        ]

        for field in self.fields.values():
            field.widget.attrs['class'] = 'form-control'

    def clean_due_date(self):
        due_date = self.cleaned_data['due_date']

        if due_date < timezone.localdate():
            raise forms.ValidationError(
                'Return date cannot be in the past.'
            )

        return due_date

    def clean(self):
        data = super().clean()

        equipment = data.get('equipment')
        quantity = data.get('quantity')

        if equipment and quantity:
            if quantity > equipment.total_quantity:
                self.add_error(
                    'quantity',
                    'Requested quantity exceeds total stock.'
                )

        return data
