from app.shared.mail.factory import get_email_sender
from app.shared.idempotency import mark_once

def send_email_job(to: str, subject: str, html: str, idem_key: str | None = None) -> None:
    if idem_key:
        if not mark_once(f"email:{idem_key}", ttl_seconds=6 * 3600):
            # ya se envió recientemente
            return

    sender = get_email_sender()
    sender.send(to=to, subject=subject, html=html)
