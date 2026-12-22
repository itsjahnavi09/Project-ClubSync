
from django.urls import path
from . import views

urlpatterns = [
    path(
        'security/',
        views.security_dashboard,
        name='security_dashboard'
    ),

    path(
        'security/scan/',
        views.run_security_scan,
        name='security_scan'
    ),

    path(
        'security/alerts/<int:pk>/review/',
        views.review_alert,
        name='review_security_alert'
    ),
]
