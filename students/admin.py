from django.contrib import admin

# Register your models here.

from django.contrib import admin
from .models import Student


@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):

    list_display = (
        'student_id',
        'full_name',
        'phone',
        'city',
        'qualification',
        'status',
    )

    list_filter = ('status', 'gender', 'city')
    search_fields = (
        'student_id',
        'full_name',
        'email',
        'phone',
    )

    readonly_fields = (
        'student_id',
        'created_at',
        'updated_at',
    )
