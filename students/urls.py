
from django.urls import path
from . import views

urlpatterns = [
    path(
        'register/',
        views.register_student,
        name='register_student'
    ),

    path(
        'profile/',
        views.student_profile,
        name='student_profile'
    ),
    
    path(
        'course-preferences/',
        views.student_course_preferences,
        name='student_course_preferences'
    ),
]
