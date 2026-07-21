import asyncio
import logging
import smtplib
from email.message import EmailMessage
from pathlib import Path

from app.core.config import settings

log = logging.getLogger("email")


def _send_sync(
    to_addrs: list[str],
    subject: str,
    body: str,
    attachment_path: str | None,
    attachment_name: str | None,
) -> None:
    message = EmailMessage()
    message["Subject"] = subject
    message["From"] = settings.SMTP_FROM
    message["To"] = ", ".join(to_addrs)
    message.set_content(body)

    if attachment_path:
        data = Path(attachment_path).read_bytes()
        message.add_attachment(
            data,
            maintype="application",
            subtype="pdf",
            filename=attachment_name or Path(attachment_path).name,
        )

    with smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT, timeout=10) as server:
        if settings.SMTP_USE_TLS:
            server.starttls()
        if settings.SMTP_USER:
            server.login(settings.SMTP_USER, settings.SMTP_PASSWORD)
        server.send_message(message)


async def send_email(
    to_addrs: list[str],
    subject: str,
    body: str,
    attachment_path: str | None = None,
    attachment_name: str | None = None,
) -> None:
    if not to_addrs:
        return

    if not settings.SMTP_HOST:
        log.warning("SMTP_HOST not set, skipping send. Would have sent: %s -> %s", subject, to_addrs)
        return

    try:
        await asyncio.to_thread(
            _send_sync, to_addrs, subject, body, attachment_path, attachment_name
        )
    except (OSError, smtplib.SMTPException) as exc:
        log.error("Failed to send email %r to %s: %s", subject, to_addrs, exc)
