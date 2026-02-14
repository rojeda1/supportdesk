from html import escape

def ticket_created_html(ticket_id: int, title: str, description: str, created_by_email: str) -> str:
    return f"""
<div style="font-family:Arial,Helvetica,sans-serif;background:#f6f7fb;padding:20px;">
  <div style="max-width:640px;margin:0 auto;background:#ffffff;border:1px solid #e5e7eb;border-radius:12px;overflow:hidden;">
    <div style="background:#0f172a;color:#fff;padding:16px 20px;">
      <div style="font-size:13px;opacity:.9;">SupportDesk</div>
      <div style="font-size:18px;font-weight:700;margin-top:4px;">Ticket creado #{ticket_id}</div>
    </div>
    <div style="padding:18px 20px;">
      <p style="margin:0 0 10px;"><strong>Título:</strong> {escape(title)}</p>
      <p style="margin:0 0 10px;"><strong>Creado por:</strong> {escape(created_by_email)}</p>
      <p style="margin:0;"><strong>Descripción:</strong></p>
      <div style="margin-top:6px;white-space:pre-line;background:#f9fafb;border:1px solid #e5e7eb;padding:12px;border-radius:10px;">
        {escape(description)}
      </div>
    </div>
    <div style="padding:12px 20px;border-top:1px solid #e5e7eb;font-size:12px;color:#6b7280;">
      Este correo fue generado automáticamente.
    </div>
  </div>
</div>
"""

def ticket_status_changed_html(ticket_id: int, old: str, new: str) -> str:
    return f"""
<div style="font-family:Arial,Helvetica,sans-serif;background:#f6f7fb;padding:20px;">
  <div style="max-width:640px;margin:0 auto;background:#ffffff;border:1px solid #e5e7eb;border-radius:12px;overflow:hidden;">
    <div style="background:#065f46;color:#fff;padding:16px 20px;">
      <div style="font-size:18px;font-weight:700;">Estado actualizado #{ticket_id}</div>
    </div>
    <div style="padding:18px 20px;">
      <p style="margin:0;"><strong>De:</strong> {escape(old)} &nbsp;→&nbsp; <strong>A:</strong> {escape(new)}</p>
    </div>
  </div>
</div>
"""
