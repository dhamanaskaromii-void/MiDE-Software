
from django.urls import path
from . import views
from django.contrib.auth import views as auth_views

urlpatterns = [
    # Login
    path(
        'login/',
        views.RoleBasedLoginView.as_view(
            template_name='accounts/login.html'
        ),
        name='login'
    ),

    # Logout
    path(
        'logout/',
        auth_views.LogoutView.as_view(),
        name='logout'
    ),

    # Temporary common dashboard
    path(
        'dashboard/',
        views.profile,
        name='dashboard'
    ),

    # Admin dashboard
    path(
        'admin_dashboard/',
        views.admin_dashboard,
        name='admin_dashboard'
    ),

    # Student dashboard
    path(
        'student_dashboard/',
        views.student_dashboard,
        name='student_dashboard'
    ),

    # Counsellor dashboard
    path(
        'counsellor_dashboard/',
        views.counsellor_dashboard,
        name='counsellor_dashboard'
    ),
    
    # Student profile
    path(
        'student/profile/',
        views.student_profile,
        name='student_profile'
    ),

]
