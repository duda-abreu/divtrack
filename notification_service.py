import os
import smtplib
from datetime import date
from email.message import EmailMessage

from database import DividendRepository
from schemas import NotificationDispatchResult, NotificationRead


def email_configured() -> bool:
    return bool(os.getenv("DIVTRACK_NOTIFICATION_EMAIL") and os.getenv("SMTP_HOST"))


def _send_email(notification: NotificationRead) -> None:
    recipient = os.environ["DIVTRACK_NOTIFICATION_EMAIL"]
    sender = os.getenv("SMTP_FROM") or os.getenv("SMTP_USER") or recipient
    message = EmailMessage()
    message["Subject"] = f"DivTrack — {notification.title}"
    message["From"] = sender
    message["To"] = recipient
    message.set_content(notification.message)

    host = os.environ["SMTP_HOST"]
    port = int(os.getenv("SMTP_PORT", "587"))
    user = os.getenv("SMTP_USER")
    password = os.getenv("SMTP_PASSWORD")
    use_ssl = os.getenv("SMTP_SSL", "false").lower() == "true"
    smtp_class = smtplib.SMTP_SSL if use_ssl else smtplib.SMTP
    with smtp_class(host, port, timeout=30) as client:
        if not use_ssl and os.getenv("SMTP_STARTTLS", "true").lower() == "true":
            client.starttls()
        if user and password:
            client.login(user, password)
        client.send_message(message)


def dispatch_due_notifications(
    repository: DividendRepository, through_date: date | None = None
) -> NotificationDispatchResult:
    created = repository.create_due_notifications(through_date or date.today())
    emailed = 0
    if email_configured():
        for notification in repository.list_notifications(pending_email_only=True):
            try:
                _send_email(notification)
            except (OSError, smtplib.SMTPException):
                continue
            else:
                repository.mark_notification_emailed(notification.id)
                emailed += 1
    return NotificationDispatchResult(created=created, emailed=emailed)
