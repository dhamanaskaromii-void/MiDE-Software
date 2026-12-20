from django.contrib import admin
from .models import AdmissionApplication


@admin.register(AdmissionApplication)
class AdmissionApplicationAdmin(admin.ModelAdmin):

    list_display = (
        'application_id',
        'student',
        'course',
        'academic_year',
        'status',
        'application_date',
    )

    list_filter = (
        'status',
        'academic_year',
    )

    search_fields = (
        'application_id',
        'student__full_name',
        'course__name',
    )

    readonly_fields = (
        'application_id',
        'application_date',
        'created_at',
        'updated_at',
    )