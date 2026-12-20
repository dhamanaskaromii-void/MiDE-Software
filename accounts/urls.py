from django.urls import path
from . import views
from django.contrib.auth import views as auth_views
from students import views as student_views

urlpatterns = [

    path(
        'login/',
        views.RoleBasedLoginView.as_view(
            template_name='accounts/login.html'
        ),
        name='login'
    ),

    path(
        'logout/',
        auth_views.LogoutView.as_view(),
        name='logout'
    ),

    path(
        'dashboard/',
        views.profile,
        name='dashboard'
    ),

    path(
        'admin_dashboard/',
        views.admin_dashboard,
        name='admin_dashboard'
    ),

    path(
        'student_dashboard/',
        views.student_dashboard,
        name='student_dashboard'
    ),

    path(
        'counsellor_dashboard/',
        views.counsellor_dashboard,
        name='counsellor_dashboard'
    ),

    path(
    'student/profile/',
    student_views.student_profile,
    name='student_profile'
),

    # Counsellor Management
    path(
        'counsellors/',
        views.counsellor_list,
        name='counsellor_list'
    ),

    path(
        'counsellors/add/',
        views.add_counsellor,
        name='add_counsellor'
    ),

    path(
        'counsellors/<int:pk>/edit/',
        views.edit_counsellor,
        name='edit_counsellor'
    ),

    path(
        'counsellors/<int:pk>/toggle-status/',
        views.toggle_counsellor_status,
        name='toggle_counsellor_status'
    ),

    path(
        'counsellors/<int:pk>/reset-password/',
        views.reset_counsellor_password,
        name='reset_counsellor_password'
    ),
]