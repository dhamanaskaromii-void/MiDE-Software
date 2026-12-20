from django.urls import path
from . import views

urlpatterns = [

    path(
        '',
        views.enquiry_list,
        name='enquiry_list'
    ),

    path(
        'add/',
        views.add_enquiry,
        name='add_enquiry'
    ),

    path(
        '<int:pk>/edit/',
        views.edit_enquiry,
        name='edit_enquiry'
    ),

    path(
        '<int:pk>/delete/',
        views.delete_enquiry,
        name='delete_enquiry'
    ),

    path(
        '<int:pk>/convert/',
        views.convert_enquiry,
        name='convert_enquiry'
    ),

]