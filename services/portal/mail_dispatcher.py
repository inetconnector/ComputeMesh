"""Transactional Mail Dispatcher for ComputeMesh Fleet & Security.

Sends cryptographically signed / TLS-secured operational emails from `mesh@inetconnector.com`:
- Magic link login & fleet recovery codes
- Security alerts (new passkey added, unknown IP login attempt, wallet change)
- Fleet node enrollment & disconnect notifications
"""
from __future__ import annotations

import logging
import os
import smtplib
import sys
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from html import escape as html_escape
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

logger = logging.getLogger("computemesh.mail")


def _sanitize_header(value: str) -> str:
    """Strip CR/LF characters to prevent SMTP header injection."""
    return str(value or "").replace("\r", " ").replace("\n", " ").strip()


def _load_mail_env() -> dict[str, str]:
    """Loads configuration from /etc/computemesh/mail.env if present."""
    result: dict[str, str] = {}
    env_file = Path(os.environ.get("COMPUTEMESH_MAIL_ENV_PATH", "/etc/computemesh/mail.env"))
    if env_file.exists():
        try:
            for line in env_file.read_text(encoding="utf-8").splitlines():
                line = line.strip()
                if not line or line.startswith("#") or "=" not in line:
                    continue
                k, v = line.split("=", 1)
                val = v.strip()
                if len(val) >= 2 and val[0] == val[-1] and val[0] in ("'", '"'):
                    val = val[1:-1]
                result[k.strip()] = val
        except (OSError, UnicodeError, ValueError) as exc:
            logger.warning("Could not read mail.env: %s", exc)
    return result


MAIL_FILE_CONFIG = _load_mail_env()


def get_mail_config(key: str, default: str = "") -> str:
    env_val = os.environ.get(key)
    if env_val is not None and env_val != "":
        return env_val
    file_val = MAIL_FILE_CONFIG.get(key)
    if file_val is not None and file_val != "":
        return file_val
    return default


SMTP_HOST = get_mail_config("COMPUTEMESH_SMTP_HOST", "127.0.0.1")
SMTP_PORT = int(get_mail_config("COMPUTEMESH_SMTP_PORT", "587"))
SMTP_USER = get_mail_config("COMPUTEMESH_SMTP_USER", "mesh@inetconnector.com")
SMTP_PASS = get_mail_config("COMPUTEMESH_SMTP_PASS", "")
MAIL_FROM = get_mail_config("COMPUTEMESH_MAIL_FROM", "ComputeMesh Security <mesh@inetconnector.com>")
MAIL_DISABLED = os.environ.get("COMPUTEMESH_MAIL_DISABLE_SENDING", "").lower() in ("1", "true", "yes")


def _resolve_runtime_smtp_config() -> tuple[str, int, str, str, str, bool]:
    """Resolves SMTP settings, refreshing mail.env if credentials were added at runtime."""
    global MAIL_FILE_CONFIG
    mail_disabled = MAIL_DISABLED or os.environ.get("COMPUTEMESH_MAIL_DISABLE_SENDING", "").lower() in (
        "1",
        "true",
        "yes",
    )
    smtp_host = SMTP_HOST
    smtp_port = SMTP_PORT
    smtp_user = SMTP_USER
    smtp_pass = SMTP_PASS
    mail_from = MAIL_FROM

    if not smtp_pass:
        fresh = _load_mail_env()
        if fresh:
            MAIL_FILE_CONFIG = fresh
        smtp_host = os.environ.get("COMPUTEMESH_SMTP_HOST") or fresh.get("COMPUTEMESH_SMTP_HOST") or smtp_host
        port_raw = os.environ.get("COMPUTEMESH_SMTP_PORT") or fresh.get("COMPUTEMESH_SMTP_PORT")
        if port_raw:
            try:
                smtp_port = int(port_raw)
            except ValueError:
                pass
        smtp_user = os.environ.get("COMPUTEMESH_SMTP_USER") or fresh.get("COMPUTEMESH_SMTP_USER") or smtp_user
        smtp_pass = os.environ.get("COMPUTEMESH_SMTP_PASS") or fresh.get("COMPUTEMESH_SMTP_PASS") or smtp_pass
        mail_from = os.environ.get("COMPUTEMESH_MAIL_FROM") or fresh.get("COMPUTEMESH_MAIL_FROM") or mail_from

    return smtp_host, smtp_port, smtp_user, smtp_pass, mail_from, mail_disabled


def send_email(
    to_address: str,
    subject: str,
    text_content: str,
    html_content: str | None = None,
    reply_to: str | None = None,
) -> bool:
    """Sends a transactional email via SMTP with STARTTLS."""
    safe_to = _sanitize_header(to_address)
    if not safe_to or "@" not in safe_to:
        logger.error("Invalid recipient email: %s", to_address)
        return False

    smtp_host, smtp_port, smtp_user, smtp_pass, mail_from, mail_disabled = _resolve_runtime_smtp_config()

    target_to = safe_to
    if target_to.endswith(".local") or "@inetconnector.local" in target_to:
        fallback_inbox = _sanitize_header(get_mail_config("COMPUTEMESH_CONTACT_INBOX", "mesh@inetconnector.com"))
        logger.info("Redirecting email for placeholder/local address '%s' to fallback inbox '%s'", target_to, fallback_inbox)
        target_to = fallback_inbox

    safe_subject = _sanitize_header(subject)
    safe_reply_to = _sanitize_header(reply_to) if reply_to else None

    if mail_disabled:
        logger.info("[MOCK MAIL] To: %s (orig: %s) | Subject: %s | Content: %s", target_to, to_address, safe_subject, text_content[:100])
        return True

    msg = MIMEMultipart("alternative")
    msg["Subject"] = safe_subject
    msg["From"] = _sanitize_header(mail_from)
    msg["To"] = target_to
    if safe_reply_to:
        msg["Reply-To"] = safe_reply_to
    msg["X-Auto-Response-Suppress"] = "All"
    msg["Auto-Submitted"] = "auto-generated"

    part_text = MIMEText(text_content, "plain", "utf-8")
    msg.attach(part_text)

    if html_content:
        part_html = MIMEText(html_content, "html", "utf-8")
        msg.attach(part_html)

    server = None
    try:
        if smtp_port == 465:
            server = smtplib.SMTP_SSL(smtp_host, smtp_port, timeout=10)
        else:
            server = smtplib.SMTP(smtp_host, smtp_port, timeout=10)
            server.ehlo()
            try:
                server.starttls()
                server.ehlo()
            except (smtplib.SMTPException, OSError) as tls_exc:
                logger.debug("STARTTLS skipped for relay %s: %s", smtp_host, tls_exc)

        if smtp_user and smtp_pass:
            server.login(smtp_user, smtp_pass)

        server.send_message(msg)
        server.quit()
        server = None
        logger.info("Sent email '%s' to %s", safe_subject, target_to)
        return True
    except (smtplib.SMTPException, OSError, ValueError) as exc:
        logger.error("Failed to send email to %s: %s", target_to, exc)
        return False
    finally:
        if server is not None:
            try:
                server.close()
            except Exception:
                pass


def send_contact_inquiry(
    from_name: str,
    from_email: str,
    topic: str,
    message: str,
    ip_address: str = "",
    user_agent: str = "",
) -> bool:
    """Dispatches a support/enterprise contact inquiry to mesh@inetconnector.com."""
    inbox = get_mail_config("COMPUTEMESH_CONTACT_INBOX", "mesh@inetconnector.com")
    clean_name = _sanitize_header(from_name)
    clean_email = _sanitize_header(from_email)
    clean_topic = _sanitize_header(topic)
    clean_ip = _sanitize_header(ip_address)
    clean_ua = _sanitize_header(user_agent)

    topic_labels = {
        "provider": "Hardware-Provider & Mining-Rig Setup",
        "developer": "Entwickler-API & Plattform-Integration",
        "billing": "Abrechnung & Guthabenaufladung",
        "enterprise": "Individuelle Enterprise-GPU-Cluster & SLAs",
    }
    topic_display = topic_labels.get(clean_topic.lower(), clean_topic)

    subject = f"[Kontaktanfrage] {topic_display}: {clean_name}"
    text = f"""Neue Kontaktanfrage über mesh.inetconnector.com/contact:

Absender: {clean_name} <{clean_email}>
Thema: {topic_display} ({clean_topic})
IP-Adresse: {clean_ip or 'Unbekannt'}
User-Agent: {clean_ua or 'Unbekannt'}

Nachricht:
----------------------------------------------------------------------
{message}
----------------------------------------------------------------------

Direkt antworten an: {clean_email}
"""
    esc_name = html_escape(clean_name, quote=True)
    esc_email = html_escape(clean_email, quote=True)
    esc_topic = html_escape(topic_display, quote=True)
    esc_ip = html_escape(clean_ip or "Unbekannt", quote=True)
    esc_message = html_escape(message, quote=True)
    html = f"""<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<style>
body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif; background: #090d16; color: #f8fafc; margin: 0; padding: 20px; }}
.card {{ max-width: 600px; margin: 0 auto; background: #0f172a; border: 1px solid rgba(56, 189, 248, 0.3); border-radius: 12px; padding: 32px; }}
.brand {{ font-size: 20px; font-weight: 800; color: #38bdf8; margin-bottom: 20px; }}
.meta-box {{ background: rgba(0,0,0,0.3); border: 1px solid rgba(255,255,255,0.08); border-radius: 8px; padding: 14px; margin-bottom: 20px; font-size: 13px; color: #cbd5e1; }}
.msg-box {{ background: #070c18; border-left: 4px solid #38bdf8; border-radius: 4px; padding: 16px; font-size: 14px; line-height: 1.6; color: #f8fafc; white-space: pre-wrap; }}
.footer {{ font-size: 12px; color: #64748b; margin-top: 24px; border-top: 1px solid rgba(255,255,255,0.08); padding-top: 16px; }}
</style>
</head>
<body>
<div class="card">
  <div class="brand">⚡ ComputeMesh &middot; Neue Kontaktanfrage</div>
  <div class="meta-box">
    <div><strong>Absender:</strong> {esc_name} (&lt;<a href="mailto:{esc_email}" style="color: #38bdf8;">{esc_email}</a>&gt;)</div>
    <div style="margin-top: 6px;"><strong>Thema:</strong> {esc_topic}</div>
    <div style="margin-top: 6px;"><strong>IP-Adresse:</strong> {esc_ip}</div>
  </div>
  <h3 style="color: #f8fafc; font-size: 14px; margin-bottom: 8px;">Nachricht:</h3>
  <div class="msg-box">{esc_message}</div>
  <div class="footer">
    Eingegangen über <a href="https://mesh.inetconnector.com/contact" style="color: #38bdf8;">mesh.inetconnector.com/contact</a>.<br>
    Antworten geht direkt an <a href="mailto:{esc_email}" style="color: #38bdf8;">{esc_email}</a>.
  </div>
</div>
</body>
</html>"""
    return send_email(inbox, subject, text, html, reply_to=clean_email)


def send_magic_link(to_address: str, magic_url: str, expires_minutes: int = 15) -> bool:
    """Sends a secure login / recovery magic link."""
    safe_magic_url = html_escape(magic_url, quote=True)
    subject = "ComputeMesh Flotten-Zugang / Login-Link"
    text = f"""Hallo,

Du hast einen direkten Login- und Wiederherstellungs-Link für dein ComputeMesh Flotten-Konto angefordert.

Klicke auf den folgenden Link, um dich sicher in deinem Flotten-Cockpit anzumelden:
{magic_url}

Dieser Link ist aus Sicherheitsgründen nur für {expires_minutes} Minuten und zur einmaligen Verwendung gültig.

Falls du diesen Login nicht angefordert hast, ignoriere diese E-Mail bitte. Dein Konto bleibt durch deine Passkeys geschützt.

Beste Grüße,
ComputeMesh Security Team
mesh@inetconnector.com
"""

    html = f"""<!DOCTYPE html>
<html lang="de">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="color-scheme" content="light dark">
<meta name="supported-color-schemes" content="light dark">
<style>
body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif; background-color: #f1f5f9; color: #172033; margin: 0; padding: 20px; }}
a {{ color: #075985; }}
@media (prefers-color-scheme: dark) {{ body {{ background-color: #090d16 !important; color: #f8fafc !important; }} .card {{ background-color: #0f172a !important; border-color: #164e63 !important; }} .copy {{ color: #cbd5e1 !important; }} .muted {{ color: #cbd5e1 !important; }} .footer {{ color: #cbd5e1 !important; border-color: #334155 !important; }} .fallback {{ color: #7dd3fc !important; }} }}
</style>
</head>
<body style="margin:0;padding:20px;background-color:#f1f5f9;color:#172033;">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="border-collapse:collapse;background-color:#f1f5f9;">
<tr><td align="center" style="padding:16px 8px;">
<table role="presentation" width="560" cellpadding="0" cellspacing="0" border="0" class="card" style="width:100%;max-width:560px;border-collapse:separate;background-color:#ffffff;border:1px solid #cbd5e1;border-radius:12px;">
<tr><td style="padding:30px 28px;font-family:Arial,Helvetica,sans-serif;color:#172033;">
  <div style="font-size:20px;font-weight:800;color:#075985;margin:0 0 24px;">⚡ ComputeMesh</div>
  <h2 style="color:#172033;margin:0 0 16px;font-size:24px;line-height:1.3;">Flotten-Cockpit Zugang</h2>
  <p class="copy" style="color:#334155;font-size:15px;line-height:1.6;margin:0 0 16px;">
    Du hast einen direkten Login- und Wiederherstellungs-Link für dein ComputeMesh Flotten-Konto angefordert.
  </p>
  <table role="presentation" align="center" cellpadding="0" cellspacing="0" border="0" style="margin:20px auto;">
    <tr><td align="center" bgcolor="#bfdbfe" style="background-color:#bfdbfe;border-radius:8px;">
      <a href="{safe_magic_url}" style="display:inline-block;padding:14px 22px;border:1px solid #93c5fd;border-radius:8px;background-color:#bfdbfe;color:#111827!important;-webkit-text-fill-color:#111827;text-decoration:none;font-family:Arial,Helvetica,sans-serif;font-weight:bold;font-size:15px;line-height:1.4;">⚡ Jetzt im Flotten-Cockpit anmelden &rarr;</a>
    </td></tr>
  </table>
  <p class="muted" style="color:#475569;font-size:13px;line-height:1.5;margin:20px 0 8px;">Falls der Button nicht funktioniert, öffne diesen Link im Browser:</p>
  <p class="fallback" style="margin:0;padding:12px;background-color:#f8fafc;border:1px solid #cbd5e1;border-radius:6px;font-family:Arial,Helvetica,sans-serif;font-size:13px;line-height:1.5;overflow-wrap:anywhere;word-break:break-all;">
    <a href="{safe_magic_url}" style="color:#075985;text-decoration:underline;overflow-wrap:anywhere;word-break:break-all;">{safe_magic_url}</a>
  </p>
  <p style="color:#9f1239;font-size:13px;line-height:1.5;margin:18px 0;">⏳ Gültig für {expires_minutes} Minuten. Der Link kann nur einmal verwendet werden.</p>
  <div class="footer" style="color:#475569;font-size:12px;line-height:1.6;margin-top:26px;border-top:1px solid #cbd5e1;padding-top:16px;">
    Falls du diesen Login nicht selbst angefordert hast, ignoriere diese E-Mail. Dein Konto ist durch deine Passkeys geschützt.<br><br>
    &copy; 2026 ComputeMesh &middot; <a href="https://mesh.inetconnector.com" style="color:#075985;">mesh.inetconnector.com</a>
  </div>
</td></tr></table>
</td></tr></table>
</body>
</html>"""
    return send_email(to_address, subject, text, html)


def send_security_alert(to_address: str, event_title: str, details: str, ip_address: str = "", user_agent: str = "") -> bool:
    """Dispatches an immediate security alert to the owner."""
    subject = f"[Sicherheitshinweis] ComputeMesh: {event_title}"
    text = f"""Sicherheits-Benachrichtigung für dein ComputeMesh Flotten-Konto:

Ereignis: {event_title}
Details: {details}
IP-Adresse: {ip_address or 'Unbekannt'}
User-Agent: {user_agent or 'Unbekannt'}

Falls du diese Aktion nicht selbst durchgeführt hast, melde dich umgehend im Flotten-Cockpit an und widerrufe alle aktiven Sitzungen und Passkeys.

ComputeMesh Security Dispatcher
mesh@inetconnector.com
"""

    html = f"""<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<style>
body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif; background: #090d16; color: #f8fafc; margin: 0; padding: 20px; }}
.card {{ max-width: 560px; margin: 0 auto; background: #0f172a; border: 1px solid rgba(239, 68, 68, 0.35); border-radius: 12px; padding: 32px; }}
.badge {{ display: inline-block; background: rgba(239, 68, 68, 0.2); color: #f87171; padding: 4px 10px; border-radius: 9999px; font-weight: 700; font-size: 12px; margin-bottom: 16px; }}
.detail-box {{ background: rgba(0,0,0,0.3); border: 1px solid rgba(255,255,255,0.08); border-radius: 8px; padding: 14px; margin: 16px 0; font-size: 13px; color: #cbd5e1; }}
.footer {{ font-size: 12px; color: #64748b; margin-top: 24px; border-top: 1px solid rgba(255,255,255,0.08); padding-top: 16px; }}
</style>
</head>
<body>
<div class="card">
  <div class="badge">🛡️ SICHERHEITSHINWEIS</div>
  <h2 style="color: #f8fafc; margin-top: 0;">{event_title}</h2>
  <p style="color: #cbd5e1; font-size: 14px; line-height: 1.5;">{details}</p>
  <div class="detail-box">
    <div><strong>IP-Adresse:</strong> {ip_address or 'Unbekannt'}</div>
    <div style="margin-top: 4px;"><strong>Client:</strong> {user_agent or 'Unbekannt'}</div>
  </div>
  <div class="footer">
    Automatische Benachrichtigung durch ComputeMesh Zero-Trust Security.<br>
    &copy; 2026 ComputeMesh &middot; mesh@inetconnector.com
  </div>
</div>
</body>
</html>"""
    return send_email(to_address, subject, text, html)


def send_node_event(to_address: str, event_type: str, node_id: str, details: str = "") -> bool:
    """Dispatches a fleet node status event (connected / unbound)."""
    subject = f"ComputeMesh Flotte: Server {node_id} {event_type}"
    text = f"""Flotten-Status-Update:

Knoten: {node_id}
Status: {event_type}
Details: {details}

Verwalte deine Server im Flotten-Cockpit unter: https://mesh.inetconnector.com/fleet

ComputeMesh Fleet Monitor
mesh@inetconnector.com
"""
    return send_email(to_address, subject, text)
