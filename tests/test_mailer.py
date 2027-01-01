"""Tests for TLS-only mailer: message building, injection guards, classification."""

from __future__ import annotations

import io
import logging
import smtplib
import ssl
import unittest
from email.message import EmailMessage
from email.utils import parseaddr, parsedate_to_datetime
from unittest import mock

from privacy_reclaim.mailer import SendResult, SmtpConfig, build_message, send_message
from privacy_reclaim.profile import Profile

PROFILE = Profile(
    name="Anna Exempelsson",
    email="anna.exempelsson@example.org",
    city="Exempelstad",
)
CONFIG = SmtpConfig(host="smtp.example.org", port=587, username="anna@example.org")
PASSWORD = "fixture-smtp-password"


class MaliciousMessage:
    """Duck-typed message with raw header values that bypass EmailMessage guards."""

    def __init__(self, **headers: str) -> None:
        self._headers = headers

    def __getitem__(self, key: str) -> str | None:
        return self._headers.get(key)


class MailerTestBase(unittest.TestCase):
    def setUp(self) -> None:
        # Safety net: any real socket attempt fails loudly.
        patcher = mock.patch(
            "socket.create_connection",
            side_effect=AssertionError("network in test"),
        )
        patcher.start()
        self.addCleanup(patcher.stop)
        self.message = build_message(
            PROFILE,
            "gdpr@broker.example.org",
            "Request for removal of personal information – Anna Exempelsson",
            "Hello, please remove my listing.",
        )


class BuildMessageTests(unittest.TestCase):
    def test_build_message_headers(self) -> None:
        msg = build_message(
            PROFILE,
            "gdpr@broker.example.org",
            "Request for removal of personal information – Anna Exempelsson",
            "Hello, please remove my listing. Björk.",
        )
        self.assertIsInstance(msg, EmailMessage)
        self.assertEqual(parseaddr(msg["From"])[1], PROFILE.email)
        self.assertEqual(parseaddr(msg["To"])[1], "gdpr@broker.example.org")
        self.assertEqual(
            msg["Subject"],
            "Request for removal of personal information – Anna Exempelsson",
        )
        parsedate_to_datetime(msg["Date"])
        self.assertIn("@", msg["Message-ID"])
        self.assertIsNone(msg["Cc"])
        self.assertIsNone(msg["Bcc"])
        self.assertEqual(msg.get_content_type(), "text/plain")
        self.assertEqual(msg.get_content_charset(), "utf-8")
        self.assertIn("Björk", msg.get_content())

    def test_build_message_rejects_injection_values(self) -> None:
        with self.assertRaises(ValueError):
            build_message(
                PROFILE,
                "gdpr@broker.example.org",
                "Subject\r\nBcc: victim@evil.example",
                "body",
            )
        bad_profile = Profile(name="Anna", email="anna@example.org")
        bad_profile.email = "anna@example.org\r\nBcc: victim@evil.example"
        with self.assertRaises(ValueError):
            build_message(
                bad_profile, "gdpr@broker.example.org", "Subject", "body"
            )
        with self.assertRaises(ValueError):
            build_message(
                PROFILE,
                "gdpr@broker.example.org\r\nBcc: victim@evil.example",
                "Subject",
                "body",
            )


class InjectionAndValidationTests(MailerTestBase):
    def test_header_injection_rejected_before_smtp(self) -> None:
        bad_messages = [
            MaliciousMessage(
                **{
                    "From": PROFILE.email,
                    "To": "gdpr@broker.example.org\r\nBcc: victim@evil.example",
                    "Subject": "Request",
                }
            ),
            MaliciousMessage(
                **{
                    "From": "anna@example.org\r\nBcc: victim@evil.example",
                    "To": "gdpr@broker.example.org",
                    "Subject": "Request",
                }
            ),
            MaliciousMessage(
                **{
                    "From": PROFILE.email,
                    "To": "gdpr@broker.example.org",
                    "Subject": "Request\r\nBcc: victim@evil.example",
                }
            ),
        ]
        with mock.patch("smtplib.SMTP") as smtp_cls, mock.patch(
            "smtplib.SMTP_SSL"
        ) as ssl_cls:
            for bad in bad_messages:
                result = send_message(CONFIG, PASSWORD, bad)
                self.assertEqual(result.status, "failed")
            smtp_cls.assert_not_called()
            ssl_cls.assert_not_called()


class TlsTests(MailerTestBase):
    def test_port_587_starttls_with_default_context(self) -> None:
        with mock.patch("smtplib.SMTP") as smtp_cls:
            smtp = smtp_cls.return_value
            smtp.has_extn.return_value = True
            result = send_message(CONFIG, PASSWORD, self.message)
        self.assertEqual(result.status, "sent")
        smtp_cls.assert_called_once()
        args, kwargs = smtp_cls.call_args
        self.assertEqual(args[:2], ("smtp.example.org", 587))
        self.assertEqual(kwargs.get("timeout"), 30)
        smtp.ehlo.assert_called()
        smtp.starttls.assert_called_once()
        _, st_kwargs = smtp.starttls.call_args
        context = st_kwargs.get("context") or smtp.starttls.call_args.args[0]
        self.assertIsNotNone(context)
        self.assertTrue(context.check_hostname)
        self.assertEqual(context.verify_mode, ssl.CERT_REQUIRED)
        smtp.login.assert_called_once_with(CONFIG.username, PASSWORD)
        smtp.send_message.assert_called_once_with(self.message)
        smtp.quit.assert_called()

    def test_port_465_ssl(self) -> None:
        config = SmtpConfig(host="smtp.example.org", port=465, username="anna@example.org")
        with mock.patch("smtplib.SMTP_SSL") as ssl_cls, mock.patch(
            "smtplib.SMTP"
        ) as plain_cls:
            smtp = ssl_cls.return_value
            result = send_message(config, PASSWORD, self.message)
        self.assertEqual(result.status, "sent")
        plain_cls.assert_not_called()
        args, kwargs = ssl_cls.call_args
        self.assertEqual(args[:2], ("smtp.example.org", 465))
        self.assertEqual(kwargs.get("timeout"), 30)
        context = kwargs.get("context")
        self.assertIsNotNone(context)
        self.assertTrue(context.check_hostname)
        self.assertEqual(context.verify_mode, ssl.CERT_REQUIRED)
        smtp.starttls.assert_not_called()
        smtp.login.assert_called_once_with(config.username, PASSWORD)
        smtp.quit.assert_called()

    def test_starttls_reissues_ehlo_before_login(self) -> None:
        events: list[str] = []
        with mock.patch("smtplib.SMTP") as smtp_cls:
            smtp = smtp_cls.return_value
            smtp.ehlo.side_effect = lambda *a, **k: events.append("ehlo")
            smtp.has_extn.side_effect = (
                lambda name: events.append(f"has_extn:{name}") or True
            )
            smtp.starttls.side_effect = lambda *a, **k: events.append("starttls")
            smtp.login.side_effect = lambda *a, **k: events.append("login")
            smtp.send_message.side_effect = (
                lambda *a, **k: (events.append("send_message"), {})[1]
            )
            result = send_message(CONFIG, PASSWORD, self.message)
        self.assertEqual(result.status, "sent")
        self.assertEqual(
            events,
            [
                "ehlo",
                "has_extn:starttls",
                "starttls",
                "ehlo",
                "login",
                "send_message",
            ],
        )

    def test_starttls_unsupported_fails_closed(self) -> None:
        with mock.patch("smtplib.SMTP") as smtp_cls:
            smtp = smtp_cls.return_value
            smtp.has_extn.return_value = False
            result = send_message(CONFIG, PASSWORD, self.message)
        self.assertEqual(result.status, "failed")
        smtp.starttls.assert_not_called()
        smtp.send_message.assert_not_called()
        smtp.login.assert_not_called()
        smtp.quit.assert_called()

        with mock.patch("smtplib.SMTP") as smtp_cls:
            smtp = smtp_cls.return_value
            smtp.has_extn.return_value = True
            smtp.starttls.side_effect = smtplib.SMTPNotSupportedError(
                "STARTTLS not supported"
            )
            result = send_message(CONFIG, PASSWORD, self.message)
        self.assertEqual(result.status, "failed")
        smtp.send_message.assert_not_called()
        smtp.login.assert_not_called()
        smtp.quit.assert_called()

    def test_plaintext_port_rejected(self) -> None:
        for port in (25, 110, 143, 2525, 0):
            config = SmtpConfig(host="smtp.example.org", port=port, username="u")
            with mock.patch("smtplib.SMTP") as smtp_cls, mock.patch(
                "smtplib.SMTP_SSL"
            ) as ssl_cls:
                result = send_message(config, PASSWORD, self.message)
            self.assertEqual(result.status, "failed")
            smtp_cls.assert_not_called()
            ssl_cls.assert_not_called()

    def test_bad_cert_fails(self) -> None:
        with mock.patch("smtplib.SMTP") as smtp_cls:
            smtp = smtp_cls.return_value
            smtp.has_extn.return_value = True
            smtp.starttls.side_effect = ssl.SSLCertVerificationError(
                "certificate verify failed"
            )
            result = send_message(CONFIG, PASSWORD, self.message)
        self.assertEqual(result.status, "failed")
        smtp.login.assert_not_called()
        smtp.send_message.assert_not_called()
        smtp.quit.assert_called()


class ClassificationTests(MailerTestBase):
    def test_auth_failure_is_failed(self) -> None:
        with mock.patch("smtplib.SMTP") as smtp_cls:
            smtp = smtp_cls.return_value
            smtp.has_extn.return_value = True
            smtp.login.side_effect = smtplib.SMTPAuthenticationError(
                535, b"authentication failed"
            )
            result = send_message(CONFIG, PASSWORD, self.message)
        self.assertEqual(result.status, "failed")
        smtp.send_message.assert_not_called()
        smtp.quit.assert_called()

    def test_recipients_refused_is_failed(self) -> None:
        with mock.patch("smtplib.SMTP") as smtp_cls:
            smtp = smtp_cls.return_value
            smtp.has_extn.return_value = True
            smtp.send_message.side_effect = smtplib.SMTPRecipientsRefused(
                {"gdpr@broker.example.org": (550, b"no such user")}
            )
            result = send_message(CONFIG, PASSWORD, self.message)
        self.assertEqual(result.status, "failed")
        smtp.quit.assert_called()

    def test_sender_refused_is_failed(self) -> None:
        config = SmtpConfig(host="smtp.example.org", port=465, username="u")
        with mock.patch("smtplib.SMTP_SSL") as ssl_cls:
            smtp = ssl_cls.return_value
            smtp.send_message.side_effect = smtplib.SMTPSenderRefused(
                553, b"sender refused", PROFILE.email
            )
            result = send_message(config, PASSWORD, self.message)
        self.assertEqual(result.status, "failed")

    def test_timeout_after_data_is_uncertain(self) -> None:
        with mock.patch("smtplib.SMTP") as smtp_cls:
            smtp = smtp_cls.return_value
            smtp.has_extn.return_value = True
            smtp.send_message.side_effect = TimeoutError("timed out")
            result = send_message(CONFIG, PASSWORD, self.message)
        self.assertEqual(result.status, "delivery_uncertain")
        smtp.quit.assert_called()

    def test_disconnect_is_uncertain(self) -> None:
        with mock.patch("smtplib.SMTP") as smtp_cls:
            smtp = smtp_cls.return_value
            smtp.has_extn.return_value = True
            smtp.send_message.side_effect = smtplib.SMTPServerDisconnected(
                "connection reset"
            )
            result = send_message(CONFIG, PASSWORD, self.message)
        self.assertEqual(result.status, "delivery_uncertain")

        with mock.patch("smtplib.SMTP") as smtp_cls:
            smtp = smtp_cls.return_value
            smtp.has_extn.return_value = True
            smtp.send_message.side_effect = smtplib.SMTPException("ambiguous")
            result = send_message(CONFIG, PASSWORD, self.message)
        self.assertEqual(result.status, "delivery_uncertain")

    def test_success_is_sent(self) -> None:
        config = SmtpConfig(host="smtp.example.org", port=465, username="u")
        with mock.patch("smtplib.SMTP_SSL") as ssl_cls:
            ssl_cls.return_value.send_message.return_value = {}
            result = send_message(config, PASSWORD, self.message)
        self.assertIsInstance(result, SendResult)
        self.assertEqual(result.status, "sent")

    def test_password_not_in_detail_or_logs(self) -> None:
        stream = io.StringIO()
        handler = logging.StreamHandler(stream)
        handler.setLevel(logging.DEBUG)
        root = logging.getLogger()
        old_level = root.level
        root.setLevel(logging.DEBUG)
        root.addHandler(handler)
        self.addCleanup(root.removeHandler, handler)
        self.addCleanup(root.setLevel, old_level)

        with mock.patch("smtplib.SMTP") as smtp_cls:
            smtp = smtp_cls.return_value
            smtp.has_extn.return_value = True
            smtp.send_message.side_effect = smtplib.SMTPException(
                f"failure with secret {PASSWORD} inside"
            )
            result = send_message(CONFIG, PASSWORD, self.message)
        self.assertNotIn(PASSWORD, result.detail)
        self.assertNotIn(PASSWORD, stream.getvalue())

    def test_connect_failure_is_failed(self) -> None:
        with mock.patch("smtplib.SMTP") as smtp_cls:
            smtp_cls.side_effect = OSError("connection refused")
            result = send_message(CONFIG, PASSWORD, self.message)
        self.assertEqual(result.status, "failed")


if __name__ == "__main__":
    unittest.main()
