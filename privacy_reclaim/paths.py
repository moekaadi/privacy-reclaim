"""State and registry path resolution for privacy-reclaim."""

from __future__ import annotations

import os
import platform
from pathlib import Path

_ENV_OVERRIDE = "PRIVACY_RECLAIM_HOME"


def default_state_dir() -> Path:
    """Return the state directory path (it is not created here).

    Order: ``PRIVACY_RECLAIM_HOME`` override, then per-OS defaults:
    Linux ``~/.privacy-reclaim``, Windows ``%LOCALAPPDATA%\\privacy-reclaim``,
    macOS ``~/Library/Application Support/privacy-reclaim``.
    """
    override = os.environ.get(_ENV_OVERRIDE)
    if override:
        return Path(override).expanduser()

    system = platform.system()
    home = Path.home()
    if system == "Windows":
        local_app_data = os.environ.get("LOCALAPPDATA")
        base = Path(local_app_data) if local_app_data else home / "AppData" / "Local"
        return base / "privacy-reclaim"
    if system == "Darwin":
        return home / "Library" / "Application Support" / "privacy-reclaim"
    return home / ".privacy-reclaim"


def ensure_state_dir(state_dir: Path | None = None) -> Path:
    """Create the state directory with restrictive permissions (0700 best-effort).

    When ``state_dir`` is given it is used as-is (callers such as
    ``profile.save_profile`` and ``safelog.setup_logging`` pass an explicit
    directory); otherwise ``default_state_dir()`` is used.
    """
    directory = Path(state_dir) if state_dir is not None else default_state_dir()
    directory.mkdir(parents=True, exist_ok=True)
    try:
        os.chmod(directory, 0o700)
    except OSError:
        pass
    return directory


def registry_dir() -> Path:
    """Return the repository's ``registries/`` directory."""
    return Path(__file__).resolve().parent.parent / "registries"
