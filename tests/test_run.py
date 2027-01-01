"""Tests for the one-line bootstrap run.py."""
import io
import os
import sys
import tarfile
import tempfile
import shutil
import unittest
import contextlib
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).parent.parent))

import run as run_module
import privacy_reclaim.cli as cli_module


def _make_tarball(entries):
    """Build a .tar.gz in memory. entries: list of (name, kind, data)."""
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode="w:gz") as tar:
        for name, kind, data in entries:
            info = tarfile.TarInfo(name)
            if kind == "file":
                payload = data.encode("utf-8")
                info.size = len(payload)
                tar.addfile(info, io.BytesIO(payload))
            elif kind == "dir":
                info.type = tarfile.DIRTYPE
                tar.addfile(info)
            elif kind == "symlink":
                info.type = tarfile.SYMTYPE
                info.linkname = data
                tar.addfile(info)
            elif kind == "hardlink":
                info.type = tarfile.LNKTYPE
                info.linkname = data
                tar.addfile(info)
    return buf.getvalue()


class _FakeResponse:
    def __init__(self, payload: bytes):
        self._payload = payload

    def read(self):
        return self._payload

    def close(self):
        pass


class TestRun(unittest.TestCase):
    def setUp(self):
        self.tmpdir = tempfile.mkdtemp()
        self.dest = Path(self.tmpdir) / "dest"
        self.orig_cache_env = os.environ.get("PRIVACY_RECLAIM_CACHE")

    def tearDown(self):
        if self.orig_cache_env is not None:
            os.environ["PRIVACY_RECLAIM_CACHE"] = self.orig_cache_env
        else:
            os.environ.pop("PRIVACY_RECLAIM_CACHE", None)
        shutil.rmtree(self.tmpdir, ignore_errors=True)

    def test_fetch_and_extract_returns_repo_root(self):
        data = _make_tarball([
            ("privacy-reclaim-main", "dir", None),
            ("privacy-reclaim-main/marker.txt", "file", "hello-v1"),
        ])
        calls = []

        def fake_urlopen(url):
            calls.append(url)
            return _FakeResponse(data)

        root = run_module.fetch_and_extract(
            url=run_module.TARBALL_URL,
            dest=self.dest,
            urlopen=fake_urlopen,
        )
        self.assertTrue(root.is_dir())
        self.assertEqual(root.name, "privacy-reclaim-main")
        self.assertEqual((root / "marker.txt").read_text(encoding="utf-8"),
                         "hello-v1")
        self.assertEqual(calls, [run_module.TARBALL_URL])

        # Second call replaces cleanly (old marker gone, new content present).
        data2 = _make_tarball([
            ("privacy-reclaim-main", "dir", None),
            ("privacy-reclaim-main/marker.txt", "file", "hello-v2"),
            ("privacy-reclaim-main/extra.txt", "file", "extra"),
        ])
        (root / "stale.txt").write_text("old", encoding="utf-8")
        root2 = run_module.fetch_and_extract(
            dest=self.dest,
            urlopen=lambda url: _FakeResponse(data2),
        )
        self.assertEqual(root2, root)
        self.assertEqual((root2 / "marker.txt").read_text(encoding="utf-8"),
                         "hello-v2")
        self.assertTrue((root2 / "extra.txt").exists())
        self.assertFalse((root2 / "stale.txt").exists())

    def test_unsafe_members_rejected(self):
        cases = [
            [("../evil", "file", "boom")],
            [("/abs/evil", "file", "boom")],
            [("privacy-reclaim-main", "dir", None),
             ("privacy-reclaim-main/link", "symlink", "/etc/passwd")],
        ]
        for entries in cases:
            data = _make_tarball(entries)
            dest = Path(self.tmpdir) / "dest_unsafe"
            with self.assertRaises(ValueError):
                run_module.fetch_and_extract(
                    dest=dest,
                    urlopen=lambda url, d=data: _FakeResponse(d),
                )
            self.assertFalse((Path(self.tmpdir) / "evil").exists())
            self.assertFalse((dest / "privacy-reclaim-main").exists())

    def test_hardlink_member_rejected(self):
        data = _make_tarball([
            ("privacy-reclaim-main", "dir", None),
            ("privacy-reclaim-main/marker.txt", "file", "ok"),
            ("privacy-reclaim-main/hard", "hardlink",
             "privacy-reclaim-main/marker.txt"),
        ])
        dest = Path(self.tmpdir) / "dest_hardlink"
        with self.assertRaises(ValueError):
            run_module.fetch_and_extract(
                dest=dest,
                urlopen=lambda url: _FakeResponse(data),
            )
        self.assertFalse((dest / "privacy-reclaim-main").exists())

    def test_multi_root_archive_rejected(self):
        data = _make_tarball([
            ("privacy-reclaim-main", "dir", None),
            ("privacy-reclaim-main/marker.txt", "file", "ok"),
            ("other-root", "dir", None),
            ("other-root/evil.txt", "file", "nope"),
        ])
        dest = Path(self.tmpdir) / "dest_multi"
        with self.assertRaises(ValueError):
            run_module.fetch_and_extract(
                dest=dest,
                urlopen=lambda url: _FakeResponse(data),
            )
        self.assertFalse(dest.exists() and any(dest.iterdir()))

    def test_download_failure_clean_error(self):
        def failing_urlopen(url):
            raise OSError("offline: simulated network failure")

        dest = Path(self.tmpdir) / "dest_fail"
        with self.assertRaises(OSError):
            run_module.fetch_and_extract(
                dest=dest,
                urlopen=failing_urlopen,
            )
        self.assertFalse((dest / "privacy-reclaim-main").exists())

        stderr = io.StringIO()
        with contextlib.redirect_stderr(stderr):
            with patch.object(run_module, "fetch_and_extract",
                              side_effect=OSError("offline")):
                rc = run_module.main()
        self.assertEqual(rc, 1)
        err = stderr.getvalue()
        self.assertIn("error", err.lower())
        self.assertNotIn("Traceback", err)

    def test_main_launches_menu_in_process(self):
        repo_root = Path(self.tmpdir) / "fake_repo"
        repo_root.mkdir()
        saved_path = list(sys.path)
        saved_argv = list(sys.argv)
        try:
            sys.argv = ["privacy_reclaim.py"]
            with patch.object(run_module, "fetch_and_extract",
                              return_value=repo_root) as mock_fetch:
                with patch.object(cli_module, "main", return_value=0) as mock_cli:
                    rc = run_module.main()
            self.assertEqual(rc, 0)
            mock_fetch.assert_called_once()
            mock_cli.assert_called_once_with([])
            self.assertEqual(sys.path[0], str(repo_root))
        finally:
            sys.path[:] = saved_path
            sys.argv[:] = saved_argv

    def test_main_forwards_args_when_run_as_script(self):
        repo_root = Path(self.tmpdir) / "fake_repo"
        repo_root.mkdir()
        saved_path = list(sys.path)
        saved_argv = list(sys.argv)
        try:
            sys.argv = ["run.py", "--demo"]
            with patch.object(run_module, "fetch_and_extract",
                              return_value=repo_root):
                with patch.object(cli_module, "main", return_value=0) as mock_cli:
                    rc = run_module.main()
            self.assertEqual(rc, 0)
            mock_cli.assert_called_once_with(["--demo"])
        finally:
            sys.path[:] = saved_path
            sys.argv[:] = saved_argv

    def test_main_forwards_args_when_piped(self):
        repo_root = Path(self.tmpdir) / "fake_repo"
        repo_root.mkdir()
        saved_path = list(sys.path)
        saved_argv = list(sys.argv)
        try:
            sys.argv = ["-", "--init"]
            with patch.object(run_module, "fetch_and_extract",
                              return_value=repo_root):
                with patch.object(cli_module, "main", return_value=0) as mock_cli:
                    rc = run_module.main()
            self.assertEqual(rc, 0)
            mock_cli.assert_called_once_with(["--init"])
        finally:
            sys.path[:] = saved_path
            sys.argv[:] = saved_argv

    def test_cache_dir_env_override(self):
        override = Path(self.tmpdir) / "custom_cache"
        os.environ["PRIVACY_RECLAIM_CACHE"] = str(override)
        self.assertEqual(run_module.cache_dir(), override)
        os.environ.pop("PRIVACY_RECLAIM_CACHE", None)
        self.assertEqual(
            run_module.cache_dir(),
            Path.home() / ".cache" / "privacy-reclaim",
        )


if __name__ == "__main__":
    unittest.main()
