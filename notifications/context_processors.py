# notificaations/context_processors.py
from .models import Notification  

def unread_notifications(request):
    if request.user.is_authenticated:
        unread_count = request.user.notifications.filter(is_read=False).count()
        return {
            "unread_count": unread_count,
            "unread_notifications": request.user.notifications.filter(is_read=False)
        }
    return {
        "unread_count": 0,
        "unread_notifications": []
    }
