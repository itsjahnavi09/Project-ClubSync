
from django.urls import path
from . import views

urlpatterns = [
    path(
        'projects/',
        views.project_list,
        name='project_list'
    ),

    path(
        'projects/add/',
        views.create_project,
        name='create_project'
    ),

    path(
        'projects/<int:pk>/',
        views.project_detail,
        name='project_detail'
    ),

    path(
        'projects/<int:pk>/tasks/add/',
        views.add_task,
        name='add_task'
    ),

    path(
        'projects/tasks/<int:task_id>/status/',
        views.update_task_status,
        name='update_task_status'
    ),


    path(
         'projects/<int:pk>/edit/',
         views.edit_project,
        name='edit_project'
    ),

    path(
          'projects/tasks/<int:task_id>/edit/',
          views.edit_task,
          name='edit_task'
     ),

]
