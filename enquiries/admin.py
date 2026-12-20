from django.contrib import admin
from .models import Enquiry


@admin.register(Enquiry)
class EnquiryAdmin(admin.ModelAdmin):

    list_display = (
        'full_name',
        'phone',
        'preferred_course',
        'status',
        'assigned_to',
        'created_at',
    )

    list_filter = (
        'status',
        'created_at',
    )

    search_fields = (
        'full_name',
        'phone',
        'email',
    )

    readonly_fields = (
        'created_at',
        'updated_at',
    )