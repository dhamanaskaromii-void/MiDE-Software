from django.contrib import admin

from .models import (
    College,
    Course,
    FeeStructure,
    EligibilityCriteria
)


class FeeStructureInline(admin.TabularInline):
    model = FeeStructure
    extra = 1


class EligibilityCriteriaInline(admin.TabularInline):
    model = EligibilityCriteria
    extra = 1


class CourseInline(admin.TabularInline):
    model = Course
    extra = 1


@admin.register(College)
class CollegeAdmin(admin.ModelAdmin):

    list_display = (
        'name',
        'institute_code',
        'college_type',
        'city',
        'district',
        'is_active',
    )

    list_filter = (
        'college_type',
        'district',
        'state',
        'is_active',
    )

    search_fields = (
        'name',
        'institute_code',
        'city',
        'district',
    )

    list_editable = ('is_active',)

    inlines = [CourseInline]

    ordering = ('name',)


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):

    list_display = (
        'name',
        'college',
        'level',
        'duration_years',
        'annual_fees',
        'is_active',
    )

    list_filter = (
        'level',
        'is_active',
    )

    search_fields = (
        'name',
        'college__name',
        'course_code',
    )

    list_editable = ('is_active',)

    inlines = [
        FeeStructureInline,
        EligibilityCriteriaInline,
    ]

    ordering = ('name',)


@admin.register(FeeStructure)
class FeeStructureAdmin(admin.ModelAdmin):

    list_display = (
        'course',
        'academic_year',
        'category',
        'tuition_fee',
        'other_fees',
        'is_verified',
    )

    list_filter = (
        'academic_year',
        'category',
        'is_verified',
    )

    search_fields = (
        'course__name',
        'course__college__name',
    )

    list_editable = ('is_verified',)


@admin.register(EligibilityCriteria)
class EligibilityCriteriaAdmin(admin.ModelAdmin):

    list_display = (
        'course',
        'academic_year',
        'minimum_percentage',
        'entrance_exam',
        'domicile_required',
        'is_verified',
    )

    list_filter = (
        'academic_year',
        'entrance_exam',
        'domicile_required',
        'is_verified',
    )

    search_fields = (
        'course__name',
        'course__college__name',
    )

    list_editable = ('is_verified',)