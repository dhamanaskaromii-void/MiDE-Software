
# Create your models here.
from django.db import models


class College(models.Model):

    COLLEGE_TYPES = [
        ('ENGINEERING', 'Engineering'),
        ('PHARMACY', 'Pharmacy'),
        ('BOTH', 'Engineering & Pharmacy'),
        ('OTHER', 'Other'),
    ]

    name = models.CharField(max_length=200)

    institute_code = models.CharField(
        max_length=50,
        unique=True,
        null=True,
        blank=True
    )

    college_type = models.CharField(
        max_length=20,
        choices=COLLEGE_TYPES,
        default='OTHER'
    )

    city = models.CharField(max_length=100)
    district = models.CharField(max_length=100)
    state = models.CharField(
        max_length=100,
        default='Maharashtra'
    )

    address = models.TextField(blank=True)

    website = models.URLField(blank=True)

    contact_email = models.EmailField(blank=True)

    contact_phone = models.CharField(
        max_length=15,
        blank=True
    )

    description = models.TextField(blank=True)

    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return self.name
    
class Course(models.Model):

    COURSE_LEVELS = [
        ('UG', 'Undergraduate'),
        ('PG', 'Postgraduate'),
        ('DIPLOMA', 'Diploma'),
    ]

    college = models.ForeignKey(
        College,
        on_delete=models.CASCADE,
        related_name='courses'
    )

    name = models.CharField(max_length=200)

    course_code = models.CharField(
        max_length=50,
        blank=True
    )

    level = models.CharField(
        max_length=20,
        choices=COURSE_LEVELS,
        default='UG'
    )

    duration_years = models.PositiveSmallIntegerField(
        default=4
    )

    annual_fees = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True
    )

    eligibility = models.TextField(blank=True)

    entrance_exam = models.CharField(
        max_length=100,
        blank=True
    )

    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return f"{self.name} - {self.college.name}"

class FeeStructure(models.Model):

    FEE_CATEGORIES = [
        ('OPEN', 'Open'),
        ('OBC', 'OBC'),
        ('SC', 'SC'),
        ('ST', 'ST'),
        ('EWS', 'EWS'),
        ('TFWS', 'TFWS'),
        ('OTHER', 'Other'),
    ]

    course = models.ForeignKey(
        Course,
        on_delete=models.CASCADE,
        related_name='fee_structures'
    )

    academic_year = models.CharField(
        max_length=9
    )

    category = models.CharField(
        max_length=20,
        choices=FEE_CATEGORIES,
        default='OPEN'
    )

    tuition_fee = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0
    )

    other_fees = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0
    )

    source_url = models.URLField(blank=True)

    is_verified = models.BooleanField(default=False)

    last_verified = models.DateField(
        null=True,
        blank=True
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-academic_year', 'category']
        unique_together = [
            'course',
            'academic_year',
            'category',
        ]

    @property
    def total_fee(self):
        return self.tuition_fee + self.other_fees

    def __str__(self):
        return (
            f"{self.course.name} - "
            f"{self.category} - "
            f"{self.academic_year}"
        )
        
class EligibilityCriteria(models.Model):

    course = models.ForeignKey(
        Course,
        on_delete=models.CASCADE,
        related_name='eligibility_criteria'
    )

    academic_year = models.CharField(
        max_length=9
    )

    minimum_percentage = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        null=True,
        blank=True
    )

    required_subjects = models.TextField(
        blank=True
    )

    entrance_exam = models.CharField(
        max_length=100,
        blank=True
    )

    minimum_exam_score = models.DecimalField(
        max_digits=8,
        decimal_places=2,
        null=True,
        blank=True
    )

    domicile_required = models.BooleanField(
        default=False
    )

    additional_requirements = models.TextField(
        blank=True
    )

    source_url = models.URLField(blank=True)

    is_verified = models.BooleanField(default=False)

    last_verified = models.DateField(
        null=True,
        blank=True
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['course', '-academic_year']

        unique_together = [
            'course',
            'academic_year',
        ]

    def __str__(self):
        return (
            f"{self.course.name} - "
            f"{self.academic_year}"
        )