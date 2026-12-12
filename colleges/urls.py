from django.urls import path
from . import views

urlpatterns = [
    path(
        '',
        views.college_list,
        name='college_list'
    ),

    path(
        'add/',
        views.add_college,
        name='add_college'
    ),

    path(
        '<int:pk>/edit/',
        views.edit_college,
        name='edit_college'
    ),

    path(
        '<int:pk>/delete/',
        views.delete_college,
        name='delete_college'
    ),
    
        # Course Management

    path(
        'courses/',
        views.course_list,
        name='course_list'
    ),

    path(
        'courses/add/',
        views.add_course,
        name='add_course'
    ),

    path(
        'courses/<int:pk>/edit/',
        views.edit_course,
        name='edit_course'
    ),

    path(
        'courses/<int:pk>/delete/',
        views.delete_course,
        name='delete_course'
    ),
]