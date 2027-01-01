"""Unit tests for portal contact form endpoint and mail dispatcher integration."""
from __future__ import annotations

import os
import shutil
import smtplib
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from services.portal import mail_dispatcher


class TestPortalContactRoutes(unittest.TestCase):
    """Verifies POST /api/v1/contact handling and email delivery to mesh@inetconnector.com."""

    def test_send_contact_inquiry_formats_email_correctly(self) -> None:
        with patch.object(mail_dispatcher, "send_email", return_value=True) as mock_send:
            ok = mail_dispatcher.send_contact_inquiry(
                from_name="Frederik Tech",
                from_email="frede@inetconnector.com",
                topic="developer",
                message="We would like to integrate 10x RTX 4090 nodes.",
                ip_address="192.168.1.100",
                user_agent="Mozilla/5.0 TestBrowser",
            )
            self.assertTrue(ok)
            self.assertTrue(mock_send.called)
            args, kwargs = mock_send.call_args
            to_addr, subject, text, _html = args
            self.assertEqual(to_addr, "mesh@inetconnector.com")
            self.assertIn("Frederik Tech", subject)
            self.assertIn("Entwickler-API", subject)
            self.assertIn("frede@inetconnector.com", text)
            self.assertIn("10x RTX 4090", text)
            self.assertEqual(kwargs.get("reply_to"), "frede@inetconnector.com")

    def test_send_contact_inquiry_escapes_html_and_sanitizes_headers(self) -> None:
        with patch.object(mail_dispatcher, "send_email", return_value=True) as mock_send:
            ok = mail_dispatcher.send_contact_inquiry(
                from_name="Evil\r\nBcc: victim@example.com <script>alert(1)</script>",
                from_email="attacker@example.com\r\nX-Injected: 1",
                topic="billing",
                message="<b>Test</b> & <script>x</script>",
                ip_address="127.0.0.1",
            )
            self.assertTrue(ok)
            _to_addr, subject, _text, html = mock_send.call_args[0]
            reply_to = mock_send.call_args[1]["reply_to"]
            self.assertNotIn("\r", subject)
            self.assertNotIn("\n", subject)
            self.assertNotIn("\r", reply_to)
            self.assertNotIn("\n", reply_to)
            self.assertNotIn("<script>", html)
            self.assertIn("&lt;script&gt;x&lt;/script&gt;", html)

    def test_send_email_respects_reply_to_header(self) -> None:
        with patch("smtplib.SMTP") as mock_smtp:
            instance = mock_smtp.return_value
            ok = mail_dispatcher.send_email(
                to_address="mesh@inetconnector.com",
                subject="Test Subject",
                text_content="Test Body",
                reply_to="customer@example.org",
            )
            self.assertTrue(ok)
            self.assertTrue(instance.send_message.called)
            sent_msg = instance.send_message.call_args[0][0]
            self.assertEqual(sent_msg["Reply-To"], "customer@example.org")
            self.assertEqual(sent_msg["To"], "mesh@inetconnector.com")

    def test_send_email_loads_mail_env_credentials_and_authenticates(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            env_path = Path(tmpdir) / "mail.env"
            env_path.write_text(
                "\n".join(
                    [
                        "COMPUTEMESH_SMTP_HOST=127.0.0.1",
                        "COMPUTEMESH_SMTP_PORT=587",
                        "COMPUTEMESH_SMTP_USER=mesh@inetconnector.com",
                        "COMPUTEMESH_SMTP_PASS='super-secret-pass'",
                        "COMPUTEMESH_MAIL_FROM=ComputeMesh <mesh@inetconnector.com>",
                    ]
                ),
                encoding="utf-8",
            )
            with (
                patch.dict(os.environ, {"COMPUTEMESH_MAIL_ENV_PATH": str(env_path)}, clear=False),
                patch.object(mail_dispatcher, "SMTP_PASS", ""),
                patch("smtplib.SMTP") as mock_smtp,
            ):
                instance = mock_smtp.return_value
                ok = mail_dispatcher.send_email(
                    to_address="mesh@inetconnector.com",
                    subject="Auth Test",
                    text_content="Hello",
                    reply_to="info@inetconnector.com",
                )
                self.assertTrue(ok)
                mock_smtp.assert_called_once_with("127.0.0.1", 587, timeout=10)
                instance.starttls.assert_called_once()
                instance.login.assert_called_once_with("mesh@inetconnector.com", "super-secret-pass")
                instance.send_message.assert_called_once()
                instance.quit.assert_called_once()

    def test_send_email_returns_false_and_closes_on_smtp_reject(self) -> None:
        with patch("smtplib.SMTP") as mock_smtp:
            instance = mock_smtp.return_value
            instance.send_message.side_effect = smtplib.SMTPRecipientsRefused(
                {"mesh@inetconnector.com": (554, b"5.7.1 Client host rejected: Access denied")}
            )
            ok = mail_dispatcher.send_email(
                to_address="mesh@inetconnector.com",
                subject="Rejected",
                text_content="Body",
            )
            self.assertFalse(ok)
            instance.close.assert_called_once()

    def test_portal_core_extracts_nested_gateway_error_message(self) -> None:
        node = shutil.which("node")
        if not node:
            self.skipTest("node not installed")
        portal_core = Path(__file__).resolve().parents[3] / "portal" / "portal-core.js"
        js_src = portal_core.read_text(encoding="utf-8")
        marker = "function extractApiErrorMessage("
        start = js_src.index(marker)
        end = js_src.index("async function handleRegistration(", start)
        helper_src = js_src[start:end]
        script = (
            helper_src
            + """
const assert = require('assert');
assert.strictEqual(
  extractApiErrorMessage({ error: { message: 'Failed to send message.', type: 'internal_error', code: 500 } }, 'fallback'),
  'Failed to send message.'
);
assert.strictEqual(
  extractApiErrorMessage({ error: 'Valid email address is required' }, 'fallback'),
  'Valid email address is required'
);
assert.strictEqual(
  extractApiErrorMessage({ error: {} }, 'fallback'),
  'fallback'
);
assert.strictEqual(
  extractApiErrorMessage({}, 'fallback'),
  'fallback'
);
"""
        )
        proc = subprocess.run([node, "-e", script], capture_output=True, text=True, check=False)
        self.assertEqual(proc.returncode, 0, msg=proc.stderr or proc.stdout)


if __name__ == "__main__":
    unittest.main()
