"""Raw key decoding and reading for the stdlib TUI (Unix termios, Windows msvcrt)."""

from __future__ import annotations

import os
import sys

_ESCAPE_SEQUENCES = {
    b"\x1b[A": "UP",
    b"\x1b[B": "DOWN",
    b"\x1b[C": "RIGHT",
    b"\x1b[D": "LEFT",
    b"\x1bOA": "UP",
    b"\x1bOB": "DOWN",
    b"\x1bOC": "RIGHT",
    b"\x1bOD": "LEFT",
}

_CONTROL_TOKENS = {
    b"\t": "TAB",
    b"\r": "ENTER",
    b"\n": "ENTER",
    b" ": "SPACE",
    b"\x7f": "BACKSPACE",
    b"\x08": "BACKSPACE",
    b"\x1b": "ESC",
    b"\x03": "EOF",
}

_WINDOWS_EXTENDED = {
    "H": "UP",
    "P": "DOWN",
    "K": "LEFT",
    "M": "RIGHT",
}


def decode_key(data: bytes) -> str:
    """Decode raw bytes into a key token, lowercase printable char, or ""."""
    if not data:
        return ""
    if data in _ESCAPE_SEQUENCES:
        return _ESCAPE_SEQUENCES[data]
    if data in _CONTROL_TOKENS:
        return _CONTROL_TOKENS[data]
    if len(data) == 1:
        try:
            char = data.decode("ascii")
        except UnicodeDecodeError:
            return ""
        if char.isprintable():
            return char.lower()
    return ""


def _read_key_unix() -> str:
    import select
    import termios
    import tty

    fd = sys.stdin.fileno()
    old_settings = None
    try:
        old_settings = termios.tcgetattr(fd)
        tty.setraw(fd)
        first = os.read(fd, 1)
        if not first:
            return "EOF"
        data = first
        if first == b"\x1b":
            ready, _, _ = select.select([fd], [], [], 0.05)
            if ready:
                second = os.read(fd, 1)
                data += second
                if second in (b"[", b"O"):
                    ready2, _, _ = select.select([fd], [], [], 0.05)
                    if ready2:
                        data += os.read(fd, 1)
        return decode_key(data)
    except (EOFError, KeyboardInterrupt):
        return "EOF"
    finally:
        if old_settings is not None:
            try:
                termios.tcsetattr(fd, termios.TCSADRAIN, old_settings)
            except Exception:
                pass


def _read_key_windows() -> str:
    import msvcrt

    try:
        char = msvcrt.getwch()
        if char in ("\x00", "\xe0"):
            second = msvcrt.getwch()
            return _WINDOWS_EXTENDED.get(second, "")
        if char == "\x03":
            raise KeyboardInterrupt
        if char == "\x1a":
            return "EOF"
        return decode_key(char.encode("utf-8", errors="ignore"))
    except (EOFError, KeyboardInterrupt):
        return "EOF"


def read_key() -> str:
    """Read one key. Returns ``"EOF"`` on EOF or interrupt (callers quit)."""
    try:
        if os.name == "nt":
            return _read_key_windows()
        return _read_key_unix()
    except (EOFError, KeyboardInterrupt):
        return "EOF"
