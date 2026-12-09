# backend/notifications/telegram_utils.py
import logging
import requests
from django.conf import settings
from logs.models import LogEntry

logger = logging.getLogger(__name__)


def send_telegram_group_message(message):
    """
    Send a message to the Telegram group.
    """
    if not getattr(settings, "TELEGRAM_GROUP_CHAT_ID", None):
        logger.debug("Skipping Telegram group notification (no group chat id).")
        return

    url = f"https://api.telegram.org/bot{settings.TELEGRAM_BOT_TOKEN}/sendMessage"
    payload = {
        "chat_id": settings.TELEGRAM_GROUP_CHAT_ID,
        "text": message,
        "parse_mode": "HTML",
    }

    try:
        response = requests.post(url, json=payload, timeout=10)
        response.raise_for_status()
        logger.info("Successfully sent Telegram group notification.")
        LogEntry.objects.create(
            level=LogEntry.LogLevel.INFO,
            message=f"Sent Telegram group notification: \"{message}\""
        )
    except requests.exceptions.RequestException as e:
        logger.error("Error sending Telegram group notification: %s", e)
        LogEntry.objects.create(
            level=LogEntry.LogLevel.ERROR,
            message=f"Error sending Telegram group notification: {e}"
        )


def send_telegram_message(user, message):
    """
    Send a Telegram message to a specific user.
    Includes error handling and audit log persistence.
    """
    if not getattr(user, "telegram_chat_id", None):
        logger.debug("Skipping Telegram message: user %s has no telegram_chat_id.", user.username)
        return
    if not getattr(user, "notify_enabled", True):
        logger.debug("Skipping Telegram message: notifications disabled for user %s.", user.username)
        return

    url = f"https://api.telegram.org/bot{settings.TELEGRAM_BOT_TOKEN}/sendMessage"
    payload = {
        "chat_id": user.telegram_chat_id,
        "text": message,
        "parse_mode": "HTML",
    }

    try:
        response = requests.post(url, json=payload, timeout=10)
        response.raise_for_status()

        logger.info("Telegram message sent successfully to %s.", user.username)
        LogEntry.objects.create(
            level=LogEntry.LogLevel.TELEGRAM,
            message=f"Sent Telegram notification to {user.username}: \"{message}\"",
            user=user
        )

    except requests.exceptions.HTTPError as http_err:
        logger.error(
            "Telegram API error for user %s: %s - %s",
            user.username,
            http_err,
            http_err.response.text,
        )
        LogEntry.objects.create(
            level=LogEntry.LogLevel.ERROR,
            message=f"Telegram API error for {user.username}: {http_err} - {http_err.response.text}",
            user=user
        )

    except requests.exceptions.RequestException as req_err:
        logger.error(
            "RequestException while sending Telegram message to %s: %s",
            user.username,
            req_err,
        )
        LogEntry.objects.create(
            level=LogEntry.LogLevel.ERROR,
            message=f"RequestException while sending Telegram message to {user.username}: {req_err}",
            user=user
        )

    except Exception as e:
        logger.exception(
            "Unexpected error while sending Telegram message to %s: %s",
            user.username,
            e,
        )
        LogEntry.objects.create(
            level=LogEntry.LogLevel.ERROR,
            message=f"Unexpected error while sending Telegram message to {user.username}: {e}",
            user=user
        )
