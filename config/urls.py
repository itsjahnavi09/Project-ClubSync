
from django.contrib import admin
from django.urls import path, include
from django.views.generic import RedirectView

from core.views import dashboard, members


urlpatterns = [
    path("admin/", admin.site.urls),

    path(
        "accounts/",
        include("accounts.urls")
    ),

    path(
        "dashboard/",
        dashboard,
        name="dashboard"
    ),

    path(
        "",
        RedirectView.as_view(
            pattern_name="dashboard",
            permanent=False
        ),
        name="home"
    ),
    path('members/', members, name='members'),
    path('', include('clubs.urls')),
    path('', include('events.urls')),
    path('', include('projects.urls')),
    path('', include('inventory.urls')),
    path('', include('monitoring.urls')),
    path('', include('reports.urls')),
]
