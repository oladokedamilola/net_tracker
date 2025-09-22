# notifications/utils.py
from notifications.models import Notification

def create_notification(recipient, title, message, url=None):
    """
    Creates a notification in the database.

    Args:
        recipient (User): The user to notify
        title (str): Title of the notification
        message (str): Text of the notification
        url (str, optional): Optional URL to the relevant object
    """
    if not recipient:
        return

    Notification.objects.create(
        recipient=recipient,
        title=title,
        message=message,
        url=url
    )
