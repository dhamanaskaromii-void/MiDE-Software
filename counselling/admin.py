from django.contrib import admin
from .models import CounsellingSession


@admin.register(CounsellingSession)
class CounsellingSessionAdmin(admin.ModelAdmin):

    list_display = (
        'student',
        'counsellor',
        'scheduled_date',
        'scheduled_time',
        'mode',
        'status',
    )

    list_filter = (
        'status',
        'mode',
        'scheduled_date',
    )

    search_fields = (
        'student__full_name',
        'student__student_id',
        'counsellor__username',
    )

    date_hierarchy = 'scheduled_date'