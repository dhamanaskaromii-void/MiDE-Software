
from django.urls import path
from . import views

urlpatterns = [
    path('', views.counselling_list, name='counselling_list'),

    path(
        'add/',
        views.add_counselling_session,
        name='add_counselling_session'
    ),

    path(
        '<int:pk>/',
        views.counselling_detail,
        name='counselling_detail'
    ),

    path(
        '<int:pk>/edit/',
        views.edit_counselling_session,
        name='edit_counselling_session'
    ),

    path(
        '<int:pk>/follow-up/complete/',
        views.complete_follow_up,
        name='complete_follow_up'
    ),
]
