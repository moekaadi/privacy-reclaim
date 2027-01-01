"""Tests for TUI key decoding and key reader."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from privacy_reclaim.tui_keys import decode_key, read_key


class TestDecodeKey(unittest.TestCase):
    def test_arrow_csi_sequences(self):
        self.assertEqual(decode_key(b"\x1b[A"), "UP")
        self.assertEqual(decode_key(b"\x1b[B"), "DOWN")
        self.assertEqual(decode_key(b"\x1b[C"), "RIGHT")
        self.assertEqual(decode_key(b"\x1b[D"), "LEFT")

    def test_arrow_ss3_sequences(self):
        self.assertEqual(decode_key(b"\x1bOA"), "UP")
        self.assertEqual(decode_key(b"\x1bOB"), "DOWN")
        self.assertEqual(decode_key(b"\x1bOC"), "RIGHT")
        self.assertEqual(decode_key(b"\x1bOD"), "LEFT")

    def test_control_tokens(self):
        self.assertEqual(decode_key(b"\t"), "TAB")
        self.assertEqual(decode_key(b"\r"), "ENTER")
        self.assertEqual(decode_key(b"\n"), "ENTER")
        self.assertEqual(decode_key(b" "), "SPACE")
        self.assertEqual(decode_key(b"\x7f"), "BACKSPACE")
        self.assertEqual(decode_key(b"\x08"), "BACKSPACE")
        self.assertEqual(decode_key(b"\x1b"), "ESC")
        self.assertEqual(decode_key(b"\x03"), "EOF")

    def test_printable_lowercased(self):
        for raw in (b"q", b"Q", b"m", b"M", b"s", b"S", b"a"):
            self.assertEqual(decode_key(raw), raw.decode().lower())

    def test_unknown_returns_empty(self):
        for raw in (b"", b"\x1b[Z", b"\x00", b"ab", b"\x1b[1;5A"):
            self.assertEqual(decode_key(raw), "")

    def test_read_key_is_callable(self):
        self.assertTrue(callable(read_key))


if __name__ == "__main__":
    unittest.main()
