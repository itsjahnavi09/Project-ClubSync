
from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import User


class MemberRegistrationForm(UserCreationForm):
    email = forms.EmailField(required=True)

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ("username", "email", "password1", "password2")

    def save(self, commit=True):
        user = super().save(commit=False)
        user.role = "MEMBER"
        user.is_staff = False
        user.is_superuser = False

        if commit:
            user.save()

        return user
