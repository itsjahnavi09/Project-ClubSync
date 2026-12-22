
from django.urls import path
from . import views

urlpatterns = [
    path(
        'equipment/',
        views.equipment_list,
        name='equipment_list'
    ),

    path(
        'equipment/add/',
        views.add_equipment,
        name='add_equipment'
    ),

    path(
        'equipment/request/',
        views.request_equipment,
        name='request_equipment'
    ),

    path(
        'equipment/requests/<int:pk>/<str:action>/',
        views.manage_request,
        name='manage_equipment_request'
    ),

path(
    'equipment/<int:pk>/edit/',
    views.edit_equipment,
    name='edit_equipment'
),

]
