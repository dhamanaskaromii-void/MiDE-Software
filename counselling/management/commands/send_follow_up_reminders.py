
from datetime import timedelta

from django.core.management.base import BaseCommand
from django.utils import timezone

from counselling.models import CounsellingSession
from notifications.utils import create_notification


class Command(BaseCommand):

    help = 'Send reminders to counsellors one day before follow-ups.'

    def handle(self, *args, **options):

        tomorrow = timezone.localdate() + timedelta(days=1)

        sessions = CounsellingSession.objects.filter(
            follow_up_date=tomorrow,
            follow_up_completed=False,
            status__in=['SCHEDULED', 'COMPLETED', 'NO_SHOW'],
            follow_up_reminder_sent=False
        ).select_related('student', 'counsellor')

        reminder_count = 0

        for session in sessions:

            create_notification(
                recipient=session.counsellor,
                title='Upcoming Counselling Follow-up',
                message=(
                    f'A follow-up with {session.student.full_name} '
                    f'is scheduled for tomorrow, '
                    f'{session.follow_up_date:%d %b %Y}.'
                ),
                notification_type='COUNSELLING',
                link='/counselling/'
            )

            session.follow_up_reminder_sent = True
            session.save(update_fields=['follow_up_reminder_sent'])

            reminder_count += 1

        self.stdout.write(
            self.style.SUCCESS(
                f'{reminder_count} follow-up reminder(s) sent.'
            )
        )
