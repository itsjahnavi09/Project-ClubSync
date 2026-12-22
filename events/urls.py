
from django.urls import path
from . import views
from . import pdf_views

urlpatterns = [
    path('events/', views.event_list, name='event_list'),

    path('events/add/', views.create_event, name='create_event'),

    path('events/<int:pk>/join/',
         views.join_event, name='join_event'),

    path('events/<int:pk>/attendance/',
         views.manage_attendance, name='manage_attendance'),
    path(
    'events/<int:pk>/pdf-attendance/',
    pdf_views.pdf_attendance,
    name='pdf_attendance'),

    path(
     'events/<int:pk>/pdf-attendance/export/',
    pdf_views.export_attendance_csv,
    name='export_attendance_csv'
    ),


]
