# backend/notifications/line_utils.py
import logging
import requests
from django.conf import settings
from logs.models import LogEntry

logger = logging.getLogger(__name__)


def send_line_push_message(user, message):
    """
    Sends a push message to a specific user via the Line Messaging API.
    """
    # 1. Check if the user has a Line User ID and has notifications enabled
    if not user.line_user_id or not user.notify_enabled:
        logger.debug(
            "Skipping LINE notification for %s (no Line ID or notifications disabled).",
            user.username,
        )
        return

    # 2. Set up the request to the Line API
    url = 'https://api.line.me/v2/bot/message/push'
    headers = {
        'Content-Type': 'application/json',
        'Authorization': f'Bearer {settings.LINE_CHANNEL_ACCESS_TOKEN}'
    }
    body = {
        'to': user.line_user_id,
        'messages': [
            {
                'type': 'text',
                'text': message
            }
        ]
    }

    # 3. Send the request
    try:
        response = requests.post(url, headers=headers, json=body, timeout=10)
        response.raise_for_status()  # Raises an exception for bad status codes (4xx or 5xx)
        logger.info("Successfully sent LINE notification to %s.", user.username)
        LogEntry.objects.create(
            level=LogEntry.LogLevel.LINE,
            message=f"Successfully sent Line notification to {user.username}: \"{message}\"",
            user=user  # Associate the log with the recipient
        )
    except requests.exceptions.RequestException as e:
        logger.error("Error sending LINE notification to %s: %s", user.username, e)
        LogEntry.objects.create(
            level=LogEntry.LogLevel.ERROR,
            message=f"Error sending LINE notification to {user.username}: {e}",
            user=user
        )
