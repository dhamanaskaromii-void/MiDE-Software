from django.db import models
from django.conf import settings
from django.core.exceptions import ValidationError


class CounsellingSession(models.Model):

    MODE_CHOICES = [
        ('IN_PERSON', 'In Person'),
        ('PHONE', 'Phone Call'),
        ('VIDEO', 'Video Call'),
    ]

    STATUS_CHOICES = [
        ('SCHEDULED', 'Scheduled'),
        ('COMPLETED', 'Completed'),
        ('CANCELLED', 'Cancelled'),
        ('NO_SHOW', 'No Show'),
    ]

    student = models.ForeignKey(
        'students.Student',
        on_delete=models.PROTECT,
        related_name='counselling_sessions'
    )

    counsellor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='counselling_sessions',
        limit_choices_to={'role': 'COUNSELLOR'}
    )

    scheduled_date = models.DateField()
    scheduled_time = models.TimeField()

    duration_minutes = models.PositiveSmallIntegerField(default=30)

    mode = models.CharField(
        max_length=20,
        choices=MODE_CHOICES,
        default='IN_PERSON'
    )

    location = models.CharField(max_length=200, blank=True)

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='SCHEDULED'
    )

    discussion_notes = models.TextField(blank=True)
    guidance_provided = models.TextField(blank=True)
    outcome = models.TextField(blank=True)

    follow_up_date = models.DateField(
        null=True,
        blank=True
    )

    follow_up_completed = models.BooleanField(default=False)
    follow_up_reminder_sent = models.BooleanField(default=False)

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name='created_counselling_sessions'
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-scheduled_date', '-scheduled_time']

    @property
    def follow_up_status(self):
        from django.utils import timezone

        if not self.follow_up_date:
            return 'NOT_SCHEDULED'

        if self.follow_up_completed:
            return 'COMPLETED'

        if self.follow_up_date < timezone.localdate():
            return 'OVERDUE'

        return 'PENDING'

    def clean(self):
        if self.duration_minutes < 1:
            raise ValidationError({
                'duration_minutes': 'Duration must be at least 1 minute.'
            })

        if self.follow_up_date and self.follow_up_date < self.scheduled_date:
            raise ValidationError({
                'follow_up_date':
                    'Follow-up date cannot be before the session date.'
            })

    def __str__(self):
        return f"{self.student.full_name} - {self.scheduled_date}"