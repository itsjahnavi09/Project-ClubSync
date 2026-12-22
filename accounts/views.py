
from django.shortcuts import render, redirect
from django.contrib.auth import login

from .forms import MemberRegistrationForm


def register_view(request):

    if request.user.is_authenticated:
        return redirect("dashboard")

    if request.method == "POST":
        form = MemberRegistrationForm(request.POST)

        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect("dashboard")

    else:
        form = MemberRegistrationForm()

    return render(
        request,
        "accounts/register.html",
        {"form": form}
    )

