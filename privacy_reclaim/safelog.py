"""Privacy-safe logging: redacting filter, 0600 log file, no PII by default."""

from __future__ import annotations

import logging
import os
import re
from pathlib import Path

from . import paths
from .profile import Profile

LOGGER_NAME = "privacy_reclaim"
LOG_FILENAME = "app.log"
REDACTED = "[REDACTED]"

_FORMAT = "%(asctime)s %(levelname)s %(name)s: %(message)s"


def redact(text: str, profile: Profile | None) -> str:
    """Replace profile PII values (name, email, city, postal_code) in text.

    Matching is literal and case-insensitive. Longest values are replaced
    first so a city inside a name cannot leave fragments behind.
    """
    if profile is None or not text:
        return text

    values = [
        profile.name,
        profile.email,
        profile.city,
        profile.postal_code,
    ]
    unique_values = sorted(
        {v for v in values if v and isinstance(v, str) and v.strip()},
        key=len,
        reverse=True,
    )
    result = text
    for value in unique_values:
        result = re.sub(re.escape(value), REDACTED, result, flags=re.IGNORECASE)
    return result


class _RedactFilter(logging.Filter):
    """Rewrite every record's rendered message through ``redact``."""

    def __init__(self, profile: Profile | None) -> None:
        super().__init__()
        self._profile = profile

    def filter(self, record: logging.LogRecord) -> bool:
        try:
            message = record.getMessage()
        except Exception:  # pragma: no cover - defensive: never drop logs
            return True
        record.msg = redact(message, self._profile)
        record.args = None
        return True


def _open_secure_log(path: Path) -> None:
    """Ensure the log file exists with 0600 permissions (best-effort)."""
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_APPEND, 0o600)
    os.close(fd)
    try:
        os.chmod(path, 0o600)
    except OSError:
        pass


def setup_logging(
    state_dir: Path, profile: Profile | None = None
) -> logging.Logger:
    """Configure the ``privacy_reclaim`` logger.

    INFO and above go to ``<state_dir>/app.log`` (mode 0600); WARNING and above
    also go to stderr. Every record is passed through ``redact`` so profile
    PII never reaches disk or the terminal.
    """
    state_dir = paths.ensure_state_dir(Path(state_dir))

    log_path = state_dir / LOG_FILENAME
    _open_secure_log(log_path)

    logger = logging.getLogger(LOGGER_NAME)
    logger.setLevel(logging.INFO)
    logger.propagate = False

    for old_handler in list(logger.handlers):
        logger.removeHandler(old_handler)
        try:
            old_handler.close()
        except Exception:  # pragma: no cover
            pass

    formatter = logging.Formatter(_FORMAT)
    redact_filter = _RedactFilter(profile)

    file_handler = logging.FileHandler(log_path, mode="a", encoding="utf-8")
    file_handler.setLevel(logging.INFO)
    file_handler.setFormatter(formatter)
    file_handler.addFilter(redact_filter)
    try:
        os.chmod(log_path, 0o600)
    except OSError:
        pass

    stderr_handler = logging.StreamHandler()
    stderr_handler.setLevel(logging.WARNING)
    stderr_handler.setFormatter(formatter)
    stderr_handler.addFilter(redact_filter)

    logger.addHandler(file_handler)
    logger.addHandler(stderr_handler)
    return logger


def close_logging() -> None:
    """Close and remove handlers from the ``privacy_reclaim`` logger."""
    logger = logging.getLogger(LOGGER_NAME)
    for handler in list(logger.handlers):
        logger.removeHandler(handler)
        try:
            handler.close()
        except Exception:  # pragma: no cover - best effort cleanup
            pass
