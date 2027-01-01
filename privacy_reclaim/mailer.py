"""TLS-only mailer: message building, injection guards, delivery classification."""

from __future__ import annotations

import smtplib
import ssl
from dataclasses import dataclass
from email.message import EmailMessage
from email.utils import formatdate, make_msgid

from .mailutil import sanitize_header, validate_address
from .profile import Profile

SMTP_TIMEOUT_SECONDS = 30
_TLS_PORTS = (465, 587)


@dataclass
class SmtpConfig:
    host: str
    port: int
    username: str


@dataclass
class SendResult:
    status: str  # "sent" | "delivery_uncertain" | "failed"
    detail: str


def _detail(exc: BaseException, password: str) -> str:
    """Return a non-sensitive detail: exception class name + SMTP code only."""
    name = type(exc).__name__
    code = getattr(exc, "smtp_code", None)
    if isinstance(code, int):
        detail = f"{name} (code {code})"
    else:
        detail = name
    if password:
        detail = detail.replace(password, "[REDACTED]")
    return detail


def build_message(
    p: Profile, to_addr: str, subject: str, body: str
) -> EmailMessage:
    """Build a plain-text UTF-8 EmailMessage with validated headers only."""
    from_addr = validate_address(p.email)
    to_addr = validate_address(to_addr)
    subject = sanitize_header(subject)

    msg = EmailMessage()
    msg["From"] = from_addr
    msg["To"] = to_addr
    msg["Subject"] = subject
    msg["Date"] = formatdate(localtime=True)
    msg["Message-ID"] = make_msgid(domain=from_addr.rsplit("@", 1)[1])
    msg.set_content(body, subtype="plain", charset="utf-8")
    return msg


def _header_text(value: object) -> str:
    if value is None:
        return ""
    return str(value)


def send_message(
    config: SmtpConfig, password: str, message: EmailMessage
) -> SendResult:
    """Send a message over TLS with strict delivery classification."""
    # 1. Validate headers BEFORE creating any SMTP object.
    try:
        from_header = message["From"]
        to_header = message["To"]
        subject_header = message["Subject"]
        cc_header = message["Cc"]
        bcc_header = message["Bcc"]
    except Exception:
        return SendResult("failed", "unreadable_headers")
    if cc_header or bcc_header:
        return SendResult("failed", "cc_bcc_not_allowed")
    try:
        validate_address(_header_text(from_header))
        validate_address(_header_text(to_header))
        sanitize_header(_header_text(subject_header))
    except (ValueError, TypeError):
        return SendResult("failed", "invalid_message_headers")

    # 2. No plaintext path exists: only implicit TLS (465) or STARTTLS (587).
    if config.port not in _TLS_PORTS:
        return SendResult("failed", "unsupported_port")

    smtp: smtplib.SMTP | None = None
    try:
        try:
            if config.port == 465:
                smtp = smtplib.SMTP_SSL(
                    config.host,
                    config.port,
                    context=ssl.create_default_context(),
                    timeout=SMTP_TIMEOUT_SECONDS,
                )
            else:
                smtp = smtplib.SMTP(
                    config.host,
                    config.port,
                    timeout=SMTP_TIMEOUT_SECONDS,
                )
                smtp.ehlo()
                if not smtp.has_extn("starttls"):
                    return SendResult("failed", "starttls_unsupported")
                smtp.starttls(context=ssl.create_default_context())
                # RFC 3207: re-issue EHLO after STARTTLS so AUTH advertised
                # only after TLS is discovered before login().
                smtp.ehlo()
        except Exception as exc:
            return SendResult("failed", _detail(exc, password))

        # 3. Authenticate; failures before DATA are definitive failures.
        try:
            smtp.login(config.username, password)
        except Exception as exc:
            return SendResult("failed", _detail(exc, password))

        # 4. Send and classify exceptions exactly per the spec.
        try:
            smtp.send_message(message)
        except (
            smtplib.SMTPRecipientsRefused,
            smtplib.SMTPSenderRefused,
            smtplib.SMTPAuthenticationError,
        ) as exc:
            return SendResult("failed", _detail(exc, password))
        except (
            TimeoutError,
            OSError,
            smtplib.SMTPServerDisconnected,
            smtplib.SMTPException,
        ) as exc:
            return SendResult("delivery_uncertain", _detail(exc, password))
        except Exception as exc:
            return SendResult("delivery_uncertain", _detail(exc, password))
        return SendResult("sent", "")

    finally:
        # 5. Always quit best-effort.
        if smtp is not None:
            try:
                smtp.quit()
            except Exception:
                pass
