from django.urls import path
from . import views
from . import exports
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
    path('register/', views.register_account, name='register'),
    path('password-reset/', auth_views.PasswordResetView.as_view(
        template_name='accounts/password_reset_form.html',
        email_template_name='accounts/password_reset_email.html',
        subject_template_name='accounts/password_reset_subject.txt',
        success_url='/accounts/password-reset/done/',
    ), name='password_reset'),
    path('password-reset/done/', auth_views.PasswordResetDoneView.as_view(
        template_name='accounts/password_reset_done.html'), name='password_reset_done'),
    path('reset/<uidb64>/<token>/', auth_views.PasswordResetConfirmView.as_view(
        template_name='accounts/password_reset_confirm.html',
        success_url='/accounts/reset/done/'), name='password_reset_confirm'),
    path('reset/done/', auth_views.PasswordResetCompleteView.as_view(
        template_name='accounts/password_reset_complete.html'), name='password_reset_complete'),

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

    # Admin data exports
    path('data-exports/', exports.data_export_center, name='data_export_center'),
    path('data-exports/students.csv', exports.export_students_csv, name='export_students_csv'),
    path('data-exports/counsellors.csv', exports.export_counsellors_csv, name='export_counsellors_csv'),
    path('data-exports/students.xlsx', exports.export_students_xlsx, name='export_students_xlsx'),
    path('data-exports/counsellors.xlsx', exports.export_counsellors_xlsx, name='export_counsellors_xlsx'),
    path('data-exports/all.xlsx', exports.export_all_xlsx, name='export_all_xlsx'),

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
