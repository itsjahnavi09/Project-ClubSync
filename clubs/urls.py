
from django.urls import path
from . import views

urlpatterns = [
    path('members/add/', views.add_member, name='add_member'),
    path('members/<int:pk>/edit/', views.edit_member, name='edit_member'),
]
