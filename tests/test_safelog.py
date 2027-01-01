"""Tests for privacy_reclaim.safelog (offline, fictitious data)."""

import logging
import os
import tempfile
import unittest
from pathlib import Path

from privacy_reclaim import safelog
from privacy_reclaim.profile import Profile

PROFILE = Profile(
    name="Anna Exempelsson",
    email="anna@example.org",
    city="Uppsala",
    postal_code="753 10",
)


class TestRedact(unittest.TestCase):
    def test_redact_replaces_all_profile_fields_case_insensitively(self):
        text = "Contact ANNA@Example.ORG or anna exempelsson in UPPSALA, 753 10."
        redacted = safelog.redact(text, PROFILE)
        lowered = redacted.lower()
        for needle in ("anna@example.org", "anna exempelsson", "uppsala", "753 10"):
            self.assertNotIn(needle, lowered)
        self.assertEqual(redacted.count("[REDACTED]"), 4)

    def test_redact_none_profile_returns_unchanged(self):
        text = "anything anna@example.org"
        self.assertEqual(safelog.redact(text, None), text)

    def test_redact_skips_missing_optional_fields(self):
        profile = Profile(name="Anna Exempelsson", email="anna@example.org")
        self.assertEqual(
            safelog.redact("Anna Exempelsson asked", profile), "[REDACTED] asked"
        )

    def test_redact_does_not_crash_on_unrelated_text(self):
        self.assertEqual(
            safelog.redact("no personal data here", PROFILE),
            "no personal data here",
        )


class TestSetupLogging(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.state_dir = Path(self._tmp.name) / "state"
        self.logger = safelog.setup_logging(self.state_dir, PROFILE)
        self.addCleanup(self._cleanup_logger)

    def _cleanup_logger(self):
        for handler in list(self.logger.handlers):
            self.logger.removeHandler(handler)
            handler.close()

    def _flush(self):
        for handler in self.logger.handlers:
            handler.flush()

    def test_logger_name_and_level(self):
        self.assertEqual(self.logger.name, "privacy_reclaim")
        self.assertEqual(self.logger.level, logging.INFO)

    def test_creates_log_file_and_handlers(self):
        log_path = self.state_dir / "app.log"
        self.assertTrue(log_path.exists())
        file_handlers = [
            h for h in self.logger.handlers if isinstance(h, logging.FileHandler)
        ]
        stream_handlers = [
            h
            for h in self.logger.handlers
            if not isinstance(h, logging.FileHandler)
            and isinstance(h, logging.StreamHandler)
        ]
        self.assertEqual(len(file_handlers), 1)
        self.assertEqual(len(stream_handlers), 1)
        self.assertEqual(file_handlers[0].level, logging.INFO)
        self.assertEqual(stream_handlers[0].level, logging.WARNING)

    @unittest.skipIf(os.name == "nt", "POSIX permissions only")
    def test_log_file_mode_0600(self):
        self.logger.info("hello")
        self._flush()
        mode = os.stat(self.state_dir / "app.log").st_mode & 0o777
        self.assertEqual(mode, 0o600)

    @unittest.skipIf(os.name == "nt", "POSIX permissions only")
    def test_state_dir_mode_0700(self):
        mode = os.stat(self.state_dir).st_mode & 0o777
        self.assertEqual(mode, 0o700)

    def test_profile_pii_is_redacted_in_file_output(self):
        self.logger.info(
            "Prepared request for Anna Exempelsson <anna@example.org> in Uppsala 753 10"
        )
        self._flush()
        content = (self.state_dir / "app.log").read_text(encoding="utf-8")
        lowered = content.lower()
        for needle in ("anna exempelsson", "anna@example.org", "uppsala", "753 10"):
            self.assertNotIn(needle, lowered)
        self.assertIn("[REDACTED]", content)

    def test_args_are_redacted_in_file_output(self):
        self.logger.info("recipient %s", "anna@example.org")
        self._flush()
        content = (self.state_dir / "app.log").read_text(encoding="utf-8")
        self.assertNotIn("anna@example.org", content.lower())
        self.assertIn("[REDACTED]", content)

    def test_repeated_setup_does_not_duplicate_file_lines(self):
        safelog.setup_logging(self.state_dir, PROFILE)
        clean_logger = logging.getLogger("privacy_reclaim")
        # second call reuses the same logger and should not stack duplicate handlers
        self.assertEqual(len(clean_logger.handlers), 2)
        clean_logger.info("single line anna@example.org")
        for handler in clean_logger.handlers:
            handler.flush()
        content = (self.state_dir / "app.log").read_text(encoding="utf-8")
        self.assertEqual(content.count("single line"), 1)
        self.assertNotIn("anna@example.org", content.lower())


if __name__ == "__main__":
    unittest.main()
