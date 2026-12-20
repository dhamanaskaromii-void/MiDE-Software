import uuid

from django.conf import settings
from django.db import models


class AdmissionApplication(models.Model):

    STATUS_CHOICES = [
        ('DRAFT', 'Draft'),
        ('SUBMITTED', 'Submitted'),
        ('UNDER_REVIEW', 'Under Review'),
        ('APPROVED', 'Approved'),
        ('REJECTED', 'Rejected'),
        ('ADMITTED', 'Admitted'),
        ('WITHDRAWN', 'Withdrawn'),
    ]

    application_id = models.CharField(
        max_length=20,
        unique=True,
        editable=False
    )

    student = models.ForeignKey(
        'students.Student',
        on_delete=models.PROTECT,
        related_name='admission_applications'
    )

    course = models.ForeignKey(
        'colleges.Course',
        on_delete=models.PROTECT,
        related_name='admission_applications'
    )

    academic_year = models.CharField(max_length=9)

    application_date = models.DateField(auto_now_add=True)

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='SUBMITTED'
    )

    remarks = models.TextField(blank=True)

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='created_admission_applications'
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def save(self, *args, **kwargs):
        if not self.application_id:
            self.application_id = (
                f"APP-{uuid.uuid4().hex[:8].upper()}"
            )
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.application_id} - {self.student.full_name}"