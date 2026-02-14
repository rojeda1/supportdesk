from app.core.config import settings
from app.shared.mail.smtp_sender import SmtpEmailSender
from app.shared.mail.console_sender import ConsoleEmailSender

def get_email_sender():
    if not settings.SMTP_HOST:
        return ConsoleEmailSender()
    return SmtpEmailSender()
