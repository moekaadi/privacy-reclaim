"""Shared mail input validation (header safety and strict addr-spec)."""

from __future__ import annotations

import re
from email.utils import parseaddr

_ADDR_SPEC_RE = re.compile(
    r"^[A-Za-z0-9.!#$%&'*+/=?^_`{|}~-]+@"
    r"[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?"
    r"(?:\.[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?)+$"
)


def _has_control_chars(value: str) -> bool:
    return any(ord(ch) < 0x20 or ord(ch) == 0x7F for ch in value)


def sanitize_header(value: str) -> str:
    """Reject header values containing CR, LF, NUL or any control character.

    Returns the value unchanged when safe.
    """
    if not isinstance(value, str):
        raise ValueError("header value must be a string")
    if _has_control_chars(value):
        raise ValueError("header value contains control characters")
    return value


def validate_address(addr: str) -> str:
    """Validate a bare email addr-spec.

    Rejects control characters, display names, multiple addresses, surrounding
    whitespace and anything that is not a strict ``local@domain.tld`` address.
    Returns the address unchanged when valid.
    """
    if not isinstance(addr, str):
        raise ValueError("email address must be a string")
    if _has_control_chars(addr):
        raise ValueError("email address contains control characters")
    if not addr:
        raise ValueError("email address is empty")
    if addr != addr.strip():
        raise ValueError("email address must not have surrounding whitespace")
    if "," in addr or ";" in addr:
        raise ValueError("multiple email addresses are not allowed")

    name, parsed = parseaddr(addr)
    if name:
        raise ValueError("display names are not allowed in email addresses")
    if parsed != addr:
        raise ValueError("email address is malformed")
    if len(addr) > 254 or not _ADDR_SPEC_RE.match(addr):
        raise ValueError("email address is not a valid addr-spec")
    return addr
