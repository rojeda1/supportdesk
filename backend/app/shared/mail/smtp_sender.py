import smtplib
from email.mime.text import MIMEText
from app.core.config import settings

class SmtpEmailSender:
    def send(self, to: str, subject: str, html: str) -> None:
        msg = MIMEText(html, "html", "utf-8")
        msg["Subject"] = subject
        msg["From"] = settings.SMTP_FROM
        msg["To"] = to

        host = settings.SMTP_HOST
        port = int(settings.SMTP_PORT)

        with smtplib.SMTP(host, port, timeout=15) as server:
            server.ehlo()
            if str(settings.SMTP_TLS) == "1":
                server.starttls()
                server.ehlo()
            if settings.SMTP_USER:
                server.login(settings.SMTP_USER, settings.SMTP_PASS)
            server.send_message(msg)
