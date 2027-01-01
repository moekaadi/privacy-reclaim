#!/usr/bin/env python3
"""One-line bootstrap: download privacy-reclaim to a cache dir and run the menu."""

from __future__ import annotations

import io
import os
import shutil
import sys
import tarfile
import tempfile
import urllib.request
from pathlib import Path

TARBALL_URL = (
    "https://github.com/moekaadi/privacy-reclaim/archive/refs/heads/main.tar.gz"
)


def cache_dir() -> Path:
    """Return the cache directory (PRIVACY_RECLAIM_CACHE env override)."""
    override = os.environ.get("PRIVACY_RECLAIM_CACHE")
    if override:
        return Path(override).expanduser()
    return Path.home() / ".cache" / "privacy-reclaim"


def _validate_members(tar: tarfile.TarFile) -> list[tarfile.TarInfo]:
    """Reject unsafe tarball members before extracting anything."""
    members = tar.getmembers()
    for member in members:
        name = member.name
        if not name or name.startswith("/") or name.startswith("\\"):
            raise ValueError(f"unsafe tarball member: {name!r}")
        if ":" in name.split("/", 1)[0]:  # Windows drive letters
            raise ValueError(f"unsafe tarball member: {name!r}")
        parts = Path(name).parts
        if any(part == ".." for part in parts):
            raise ValueError(f"unsafe tarball member: {name!r}")
        if member.issym() or member.islnk():
            raise ValueError(f"link tarball member not allowed: {name!r}")
        if not (member.isfile() or member.isdir()):
            raise ValueError(f"unsupported tarball member type: {name!r}")
    return members


def fetch_and_extract(
    url: str = TARBALL_URL,
    dest: Path | None = None,
    urlopen=urllib.request.urlopen,
) -> Path:
    """Download the repo tarball and extract it safely under ``dest``.

    Returns the extracted repo root (``dest/repo``) and replaces any previous
    copy cleanly. Raises on download or archive errors without leaving a
    partial extracted tree in place.
    """
    target_dir = Path(dest) if dest is not None else cache_dir()
    response = urlopen(url)
    try:
        data = response.read()
    finally:
        close = getattr(response, "close", None)
        if close is not None:
            close()
    if not isinstance(data, (bytes, bytearray)):
        raise ValueError("download did not return bytes")

    target_dir.mkdir(parents=True, exist_ok=True)
    temp_root = Path(tempfile.mkdtemp(dir=target_dir, prefix=".extract-"))
    try:
        with tarfile.open(fileobj=io.BytesIO(data), mode="r:gz") as tar:
            _validate_members(tar)
            if hasattr(tarfile, "data_filter"):
                tar.extractall(temp_root, filter="data")
            else:
                tar.extractall(temp_root)

        entries = list(temp_root.iterdir())
        if len(entries) != 1 or not entries[0].is_dir():
            raise ValueError("unexpected archive layout")
        extracted = entries[0]

        target = target_dir / extracted.name
        if target.exists():
            shutil.rmtree(target)
        os.replace(extracted, target)
    finally:
        if temp_root.exists():
            shutil.rmtree(temp_root, ignore_errors=True)
    return target


def main(argv: list[str] | None = None) -> int:
    """Fetch, extract and run the CLI (menu by default) in-process.

    When launched through a pipe (``curl ... | python3 - [args]``) or
    ``python -c`` the extra arguments are forwarded to the CLI, so the
    one-line bootstrap can run ``--init`` and every other flag too.
    """
    if argv is None:
        piped = bool(sys.argv) and sys.argv[0] in ("-", "-c")
        argv = list(sys.argv[1:]) if piped else []
    try:
        print("Downloading privacy-reclaim...")
        repo_root = fetch_and_extract()
        print(f"Using {repo_root}")
    except (OSError, tarfile.TarError, ValueError) as exc:
        print(
            "error: could not download or extract privacy-reclaim "
            f"({type(exc).__name__}); check your network connection "
            "or the downloaded archive",
            file=sys.stderr,
        )
        return 1

    sys.path.insert(0, str(repo_root))
    try:
        from privacy_reclaim import cli
    except ImportError as exc:
        print(
            f"error: downloaded copy could not be loaded ({type(exc).__name__})",
            file=sys.stderr,
        )
        return 1
    return cli.main(argv)


if __name__ == "__main__":
    sys.exit(main())
