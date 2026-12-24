
from .models import UserNotification


def create_notification(
    recipient,
    title,
    message,
    notification_type='GENERAL',
    link=''
):
    return UserNotification.objects.create(
        recipient=recipient,
        title=title,
        message=message,
        notification_type=notification_type,
        link=link
    )
