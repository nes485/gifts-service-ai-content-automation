"""
Notification Service
---------------------
Sends an email notification to the content manager (e.g. Jan) whenever
new AI-generated content is ready for review, using standard SMTP.
"""

import logging
import os
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

logger = logging.getLogger(__name__)


class NotificationServiceError(Exception):
    """Raised when sending the notification email fails."""


def send_notification_email(subject: str, body: str) -> None:
    """
    Send a plain-text email notification via SMTP.

    Args:
        subject: Email subject line.
        body: Plain-text email body.

    Raises:
        NotificationServiceError: If SMTP configuration is missing or
            sending fails.
    """
    host = os.getenv("SMTP_HOST")
    port = os.getenv("SMTP_PORT")
    username = os.getenv("SMTP_USERNAME")
    password = os.getenv("SMTP_PASSWORD")
    sender = os.getenv("NOTIFICATION_SENDER_EMAIL", username)
    recipient = os.getenv("NOTIFICATION_RECIPIENT_EMAIL")

    if not all([host, port, username, password, recipient]):
        raise NotificationServiceError(
            "SMTP settings are incomplete. Check SMTP_HOST, SMTP_PORT, "
            "SMTP_USERNAME, SMTP_PASSWORD and NOTIFICATION_RECIPIENT_EMAIL "
            "in your .env file."
        )

    message = MIMEMultipart()
    message["From"] = sender
    message["To"] = recipient
    message["Subject"] = subject
    message.attach(MIMEText(body, "plain"))

    try:
        with smtplib.SMTP(host, int(port)) as server:
            server.starttls()
            server.login(username, password)
            server.sendmail(sender, recipient, message.as_string())
        logger.info("Notification email sent to %s", recipient)

    except smtplib.SMTPException as exc:
        logger.error("Failed to send notification email: %s", exc)
        raise NotificationServiceError(
            f"Could not send notification email: {exc}"
        ) from exc
