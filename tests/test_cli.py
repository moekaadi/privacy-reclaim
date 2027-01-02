"""Tests for CLI wiring and safety gates."""
import sys
import unittest
import tempfile
import os
import json
import io
import contextlib
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).parent.parent))

from privacy_reclaim.cli import main
from privacy_reclaim.profile import Profile, save_profile
from privacy_reclaim.registry import load_registry
from privacy_reclaim.state import StateDB
from privacy_reclaim.mailer import SendResult


class TestCLI(unittest.TestCase):
    def setUp(self):
        self.tmpdir = tempfile.mkdtemp()
        self.fixtures_dir = Path(__file__).parent / "fixtures"

        # Point the state dir at the tmp dir.
        self.old_env = os.environ.get("PRIVACY_RECLAIM_HOME")
        os.environ["PRIVACY_RECLAIM_HOME"] = self.tmpdir
        state_dir = Path(self.tmpdir)
        state_dir.mkdir(exist_ok=True)

        # Seed a real profile (no profile-internal mocking needed).
        save_profile(
            Profile(
                name="Anna Exempelsson",
                email="anna.exempelsson@example.com",
            ),
            state_dir,
        )

    def tearDown(self):
        if self.old_env is not None:
            os.environ["PRIVACY_RECLAIM_HOME"] = self.old_env
        else:
            os.environ.pop("PRIVACY_RECLAIM_HOME", None)
        import shutil
        shutil.rmtree(self.tmpdir, ignore_errors=True)

    def _write_settings(self):
        settings = {
            "host": "smtp.example.org",
            "port": 587,
            "username": "user",
        }
        (Path(self.tmpdir) / "settings.json").write_text(
            json.dumps(settings), encoding="utf-8"
        )

    def test_default_is_dry_run_no_db_writes_no_smtp(self):
        """Run --se; assert DB has zero rows, SMTP mocks untouched, output contains preview."""
        with patch('privacy_reclaim.cli.socket.create_connection') as mock_socket:
            mock_socket.side_effect = Exception("Safety net: no network calls")

            with patch('privacy_reclaim.cli.smtplib.SMTP') as mock_smtp:
                with patch('privacy_reclaim.cli.smtplib.SMTP_SSL') as mock_smtp_ssl:
                    return_code = main(
                        ["--se"],
                        registry_dir=self.fixtures_dir
                    )

                    self.assertEqual(return_code, 0)
                    mock_smtp.assert_not_called()
                    mock_smtp_ssl.assert_not_called()
                    mock_socket.assert_not_called()

                    # Dry-run must write zero request rows.
                    import sqlite3
                    conn = sqlite3.connect(str(Path(self.tmpdir) / "state.db"))
                    cursor = conn.cursor()
                    cursor.execute("SELECT COUNT(*) FROM requests")
                    count = cursor.fetchone()[0]
                    conn.close()
                    self.assertEqual(count, 0)

    def test_dry_run_beats_send(self):
        """--dry-run should win over --send."""
        with patch('privacy_reclaim.cli.sys.stdin.isatty', return_value=True):
            with patch('privacy_reclaim.cli.input', return_value="SEND"):
                with patch('privacy_reclaim.cli.smtplib.SMTP') as mock_smtp:
                    with patch('privacy_reclaim.cli.print') as mock_print:
                        return_code = main(
                            ["--se", "--dry-run", "--send"],
                            registry_dir=self.fixtures_dir
                        )

                        self.assertEqual(return_code, 0)

                        mock_print_calls = mock_print.call_args_list
                        dry_run_note_found = any(
                            "dry-run beats --send" in str(call).lower()
                            or "--dry-run beats" in str(call)
                            for call in mock_print_calls
                        )
                        self.assertTrue(
                            dry_run_note_found,
                            "Should note that dry-run beats send",
                        )

                        mock_smtp.assert_not_called()

    def test_send_requires_tty(self):
        """isatty False → exit 2, no SMTP."""
        with patch('privacy_reclaim.cli.sys.stdin.isatty', return_value=False):
            with patch('privacy_reclaim.cli.smtplib.SMTP') as mock_smtp:
                return_code = main(
                    ["--se", "--send"],
                    registry_dir=self.fixtures_dir
                )

                self.assertEqual(return_code, 2)
                mock_smtp.assert_not_called()

    def test_send_requires_typed_authorization(self):
        """input returns "yes" → abort, no SMTP."""
        with patch('privacy_reclaim.cli.sys.stdin.isatty', return_value=True):
            with patch('privacy_reclaim.cli.input', return_value="yes"):
                with patch('privacy_reclaim.cli.smtplib.SMTP') as mock_smtp:
                    with patch('privacy_reclaim.cli.getpass.getpass', return_value="pass"):
                        return_code = main(
                            ["--se", "--send"],
                            registry_dir=self.fixtures_dir
                        )

                        self.assertEqual(return_code, 0)
                        mock_smtp.assert_not_called()

    def test_multi_country_selection(self):
        """--se --dk --us plans services from all three countries."""
        with patch('privacy_reclaim.cli.sys.stdin.isatty', return_value=True):
            with patch('privacy_reclaim.cli.print') as mock_print:
                return_code = main(
                    ["--se", "--dk", "--us", "--dry-run"],
                    registry_dir=self.fixtures_dir
                )

                self.assertEqual(return_code, 0)
                output = "\n".join(str(c) for c in mock_print.call_args_list)
                self.assertIn("se-testbroker", output)
                self.assertIn("dk-testbroker-a", output)
                self.assertIn("us-testbroker", output)

    def test_all_includes_eu_message(self):
        """--all includes EU message."""
        with patch('privacy_reclaim.cli.sys.stdin.isatty', return_value=True):
            with patch('privacy_reclaim.cli.print') as mock_print:
                return_code = main(
                    ["--all", "--dry-run"],
                    registry_dir=self.fixtures_dir
                )

                self.assertEqual(return_code, 0)

                mock_print_calls = mock_print.call_args_list
                eu_message_found = any(
                    "EU registry" in str(call) or "planned" in str(call).lower()
                    for call in mock_print_calls
                )
                self.assertTrue(eu_message_found, "Should mention EU registry")

    def test_limit_rejects_six(self):
        """--limit 6 should exit 2."""
        return_code = main(
            ["--se", "--limit", "6"],
            registry_dir=self.fixtures_dir
        )

        self.assertEqual(return_code, 2)

    def test_language_override(self):
        """--dk --language en → English subject and body in preview."""
        with patch('privacy_reclaim.cli.sys.stdin.isatty', return_value=True):
            with patch('privacy_reclaim.cli.print') as mock_print:
                return_code = main(
                    ["--dk", "--language", "en", "--dry-run"],
                    registry_dir=self.fixtures_dir
                )

                self.assertEqual(return_code, 0)
                output = "\n".join(str(c) for c in mock_print.call_args_list)
                self.assertIn(
                    "Request for removal of personal information", output
                )
                self.assertIn(
                    "I request deletion of my personal information under "
                    "Article 17 of the GDPR.",
                    output,
                )

    def test_list_and_status(self):
        """Seed DB; assert --list columns/content and --status content, no PII."""
        state_dir = Path(self.tmpdir)
        profile = Profile(
            name="Anna Exempelsson",
            email="anna.exempelsson@example.com",
        )
        db = StateDB(state_dir / "state.db")
        db.record_request(
            profile.profile_id,
            "se-testbroker",
            "SE",
            "email",
            "gdpr@se-testbroker.example.org",
            state="sent",
        )
        db.close()

        with patch('privacy_reclaim.cli.print') as mock_print:
            return_code = main(
                ["--list"],
                registry_dir=self.fixtures_dir
            )
            self.assertEqual(return_code, 0)
            list_output = "\n".join(
                str(call) for call in mock_print.call_args_list
            )

        # Columns per brief 9: id/name/country/methods/last_verified/status.
        for column in ("id", "name", "country", "methods", "last_verified", "status"):
            self.assertIn(column, list_output)
        self.assertTrue(
            any(
                "se-testbroker" in str(call)
                and "Testbroker Sweden" in str(call)
                and "email,self_service" in str(call)
                and "2027-01-01" in str(call)
                and "active" in str(call)
                for call in mock_print.call_args_list
            ),
            "se-testbroker row should show id/name/methods/last_verified/status",
        )
        self.assertIn("UNVERIFIED", list_output)
        self.assertNotIn("anna.exempelsson@example.com", list_output)
        self.assertNotIn("Anna Exempelsson", list_output)

        with patch('privacy_reclaim.cli.print') as mock_print:
            return_code = main(
                ["--status"],
                registry_dir=self.fixtures_dir
            )
            self.assertEqual(return_code, 0)
            status_output = "\n".join(
                str(call) for call in mock_print.call_args_list
            )

        self.assertIn("se-testbroker", status_output)
        self.assertIn("sent", status_output)
        self.assertNotIn("anna.exempelsson@example.com", status_output)
        self.assertNotIn("Anna Exempelsson", status_output)

    def test_confirm_complete_manual_resolve(self):
        """State transitions via CLI; resolve only from uncertain; empty → exit 1."""
        state_dir = Path(self.tmpdir)
        profile = Profile(
            name="Anna Exempelsson",
            email="anna.exempelsson@example.com",
        )
        pid = profile.profile_id
        db = StateDB(state_dir / "state.db")
        db.record_request(
            pid, "dk-testbroker-a", "DK", "email",
            "privacy@dk-shared.example.org", state="sent",
        )
        db.record_request(
            pid, "dk-testbroker-c", "DK", "email",
            "privacy-unverified@dk-testbroker-c.example.org",
            state="manual_required",
        )
        db.record_request(
            pid, "se-testbroker", "SE", "email",
            "gdpr@se-testbroker.example.org", state="delivery_uncertain",
        )
        db.close()

        self.assertEqual(
            main(["--complete-manual", "dk-testbroker-c"], registry_dir=self.fixtures_dir),
            0,
        )
        self.assertEqual(
            main(["--confirm", "dk-testbroker-a"], registry_dir=self.fixtures_dir),
            0,
        )
        self.assertEqual(
            main(["--resolve", "se-testbroker", "sent"], registry_dir=self.fixtures_dir),
            0,
        )

        db = StateDB(state_dir / "state.db")
        states = {row["service_id"]: row["state"] for row in db.history(pid)}
        db.close()
        self.assertEqual(states["dk-testbroker-c"], "manual_done")
        self.assertEqual(states["dk-testbroker-a"], "removal_confirmed")
        self.assertEqual(states["se-testbroker"], "sent")

        # --resolve only applies to delivery_uncertain rows.
        self.assertEqual(
            main(["--resolve", "dk-testbroker-a", "failed"],
                 registry_dir=self.fixtures_dir),
            1,
        )
        # 0-eligible-row commands exit 1.
        self.assertEqual(
            main(["--confirm", "us-testbroker"], registry_dir=self.fixtures_dir),
            1,
        )
        self.assertEqual(
            main(["--complete-manual", "us-testbroker"], registry_dir=self.fixtures_dir),
            1,
        )
        self.assertEqual(
            main(["--resolve", "us-testbroker", "sent"], registry_dir=self.fixtures_dir),
            1,
        )

    def test_de_flag_rejected(self):
        """--de should be rejected (not a valid flag)."""
        return_code = main(
            ["--de"],
            registry_dir=self.fixtures_dir
        )
        self.assertEqual(return_code, 2)

    def test_no_country_flag_usage_error(self):
        """No country flag → usage error exit 2 (except status/list/init/confirm/complete-manual/resolve)."""
        return_code = main(
            ["--dry-run"],
            registry_dir=self.fixtures_dir
        )
        self.assertEqual(return_code, 2)

    def test_limit_rejects_nine_for_list(self):
        """--limit 9 must exit 2 even for --list (validation for all modes)."""
        self.assertEqual(
            main(["--limit", "9", "--list"], registry_dir=self.fixtures_dir),
            2,
        )
        self.assertEqual(
            main(["--limit", "0", "--list"], registry_dir=self.fixtures_dir),
            2,
        )

    def test_send_authorization_requires_exact_send(self):
        """input ' SEND ' (spaces) must abort and send nothing."""
        with patch('privacy_reclaim.cli.sys.stdin.isatty', return_value=True):
            with patch('privacy_reclaim.cli.input', return_value=" SEND "):
                with patch('privacy_reclaim.cli.smtplib.SMTP') as mock_smtp:
                    with patch('privacy_reclaim.cli.smtplib.SMTP_SSL') as mock_smtp_ssl:
                        with patch('privacy_reclaim.cli.getpass.getpass', return_value="pass"):
                            return_code = main(
                                ["--se", "--send"],
                                registry_dir=self.fixtures_dir
                            )
                            self.assertEqual(return_code, 0)
                            mock_smtp.assert_not_called()
                            mock_smtp_ssl.assert_not_called()

        import sqlite3
        conn = sqlite3.connect(str(Path(self.tmpdir) / "state.db"))
        count = conn.execute("SELECT COUNT(*) FROM requests").fetchone()[0]
        conn.close()
        self.assertEqual(count, 0)

    def test_corrupt_registry_exits_1_without_traceback(self):
        """Corrupt registry → clean exit 1 with stderr message, no traceback."""
        bad_dir = Path(self.tmpdir) / "badreg"
        bad_dir.mkdir()
        (bad_dir / "se.json").write_text("{not valid json", encoding="utf-8")
        with contextlib.redirect_stderr(io.StringIO()) as err:
            return_code = main(["--se"], registry_dir=bad_dir)
        self.assertEqual(return_code, 1)
        self.assertIn("error", err.getvalue().lower())
        self.assertNotIn("Traceback", err.getvalue())

    def test_invalid_port_exits_1_cleanly(self):
        """Non-numeric SMTP port → clean exit 1 without traceback."""
        (Path(self.tmpdir) / "settings.json").write_text(
            json.dumps({"host": "smtp.example.org", "port": "not-a-number", "username": "user"}),
            encoding="utf-8",
        )
        with patch('privacy_reclaim.cli.sys.stdin.isatty', return_value=True):
            with patch('privacy_reclaim.cli.input', return_value="SEND"):
                with patch('privacy_reclaim.cli.getpass.getpass', return_value="pass"):
                    with patch('privacy_reclaim.cli.smtplib.SMTP') as mock_smtp:
                        with contextlib.redirect_stderr(io.StringIO()) as err:
                            return_code = main(
                                ["--se", "--send"],
                                registry_dir=self.fixtures_dir
                            )
                        self.assertEqual(return_code, 1)
                        mock_smtp.assert_not_called()
        self.assertNotIn("Traceback", err.getvalue())

    def test_send_eof_at_smtp_host_prompt_cancels_cleanly(self):
        """EOFError at SMTP host prompt → rc 0, clean cancel, no SMTP, no email rows."""
        with patch('privacy_reclaim.cli.sys.stdin.isatty', return_value=True):
            with patch(
                'privacy_reclaim.cli.input',
                side_effect=["SEND", EOFError("eof")],
            ):
                with patch('privacy_reclaim.cli.smtplib.SMTP') as mock_smtp:
                    with patch('privacy_reclaim.cli.smtplib.SMTP_SSL') as mock_smtp_ssl:
                        with contextlib.redirect_stderr(io.StringIO()) as err:
                            return_code = main(
                                ["--se", "--send"],
                                registry_dir=self.fixtures_dir
                            )
        self.assertEqual(return_code, 0)
        self.assertIn("Send cancelled", err.getvalue())
        self.assertNotIn("Traceback", err.getvalue())
        mock_smtp.assert_not_called()
        mock_smtp_ssl.assert_not_called()
        db = StateDB(Path(self.tmpdir) / "state.db")
        try:
            rows = db.history()
        finally:
            db.close()
        self.assertEqual([r for r in rows if r["request_type"] == "email"], [])

    def test_second_run_skips_sent(self):
        """Full mocked send run, then second --se --send with SEND → duplicate skip, SMTP not called again."""
        self._write_settings()
        with patch('privacy_reclaim.cli.sys.stdin.isatty', return_value=True):
            with patch('privacy_reclaim.cli.input', return_value="SEND"):
                with patch('privacy_reclaim.cli.getpass.getpass', return_value="pass"):
                    with patch('privacy_reclaim.workflow.send_message') as mock_send:
                        mock_send.return_value = SendResult("sent", "")
                        rc1 = main(
                            ["--se", "--send"],
                            registry_dir=self.fixtures_dir
                        )
                        self.assertEqual(rc1, 0)
                        self.assertEqual(mock_send.call_count, 1)

                        rc2 = main(
                            ["--se", "--send"],
                            registry_dir=self.fixtures_dir
                        )
                        self.assertEqual(rc2, 0)
                        self.assertEqual(mock_send.call_count, 1)

    def test_init_creates_profile(self):
        """--init creates profile."""
        with patch('privacy_reclaim.cli.sys.stdin.isatty', return_value=True):
            with patch(
                'privacy_reclaim.cli.input',
                side_effect=["Test User", "test@example.org", "", "", "", ""],
            ):
                with patch('privacy_reclaim.cli.print') as mock_print:
                    return_code = main(
                        ["--init"],
                        registry_dir=self.fixtures_dir
                    )

                    self.assertEqual(return_code, 0)

                    profile_path = Path(self.tmpdir) / "profile.json"
                    self.assertTrue(profile_path.exists())


    def test_zero_args_tty_enters_tui(self):
        """Zero args on a TTY -> run_tui called with combined SE/DK/US services."""
        with patch('privacy_reclaim.cli.sys.stdin.isatty', return_value=True):
            with patch('privacy_reclaim.cli.sys.stdout.isatty', return_value=True):
                with patch('privacy_reclaim.cli.run_tui', return_value=0) as mock_tui:
                    return_code = main([], registry_dir=self.fixtures_dir)
        self.assertEqual(return_code, 0)
        mock_tui.assert_called_once()
        args, kwargs = mock_tui.call_args
        self.assertEqual(len(args), 3)
        services, profile, db = args
        expected_ids = [
            s.id
            for country in ("SE", "DK", "US")
            for s in load_registry(country, self.fixtures_dir)
        ]
        self.assertEqual([s.id for s in services], expected_ids)
        self.assertEqual(profile.name, "Anna Exempelsson")
        self.assertEqual(profile.email, "anna.exempelsson@example.com")
        self.assertIsInstance(db, StateDB)
        self.assertEqual(kwargs.get("state_dir"), Path(self.tmpdir))

    def test_demo_tty_uses_temp_state_and_fictional_profile(self):
        captured = {}
        before = set(Path(self.tmpdir).iterdir())

        def fake_run_tui(services, profile, db, state_dir, **kwargs):
            captured["services"] = services
            captured["profile"] = profile
            captured["db"] = db
            captured["state_dir"] = Path(state_dir)
            captured["exists"] = Path(state_dir).exists()
            captured["open_fn"] = kwargs.get("open_fn")
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                captured["open_result"] = kwargs["open_fn"](
                    "https://example.org/demo"
                )
            captured["sim_output"] = out.getvalue()
            return 0

        with patch('privacy_reclaim.cli.sys.stdin.isatty', return_value=True):
            with patch('privacy_reclaim.cli.sys.stdout.isatty', return_value=True):
                with patch(
                    'privacy_reclaim.cli.run_tui', side_effect=fake_run_tui
                ) as mock_tui:
                    return_code = main(["--demo"], registry_dir=self.fixtures_dir)
        self.assertEqual(return_code, 0)
        mock_tui.assert_called_once()
        profile = captured["profile"]
        self.assertEqual(profile.name, "Anna Exempelsson")
        self.assertEqual(profile.email, "anna.exempelsson@example.com")
        self.assertEqual(profile.city, "Exempelstad")
        self.assertEqual(profile.postal_code, "123 45")
        self.assertEqual(profile.country, "Sweden")
        self.assertEqual(profile.birth_year, 1980)
        expected_ids = [
            s.id
            for country in ("SE", "DK", "US")
            for s in load_registry(country, self.fixtures_dir)
        ]
        self.assertEqual([s.id for s in captured["services"]], expected_ids)
        self.assertIsInstance(captured["db"], StateDB)
        state_dir = captured["state_dir"]
        self.assertTrue(captured["exists"])
        self.assertNotEqual(state_dir.resolve(), Path(self.tmpdir).resolve())
        self.assertTrue(state_dir.name.startswith("privacy-reclaim-demo-"))
        self.assertFalse(state_dir.exists())
        self.assertIsNone(captured["open_result"])
        self.assertIn(
            "SIMULATED: would open https://example.org/demo",
            captured["sim_output"],
        )
        self.assertEqual(set(Path(self.tmpdir).iterdir()), before)
        import logging
        from privacy_reclaim.safelog import LOGGER_NAME
        self.assertEqual(logging.getLogger(LOGGER_NAME).handlers, [])

    def test_demo_non_tty_exits_2(self):
        with patch('privacy_reclaim.cli.sys.stdin.isatty', return_value=False):
            with patch('privacy_reclaim.cli.sys.stdout.isatty', return_value=False):
                with patch('privacy_reclaim.cli.run_tui') as mock_tui:
                    with contextlib.redirect_stderr(io.StringIO()) as err:
                        return_code = main(["--demo"], registry_dir=self.fixtures_dir)
        self.assertEqual(return_code, 2)
        mock_tui.assert_not_called()
        self.assertIn("error", err.getvalue().lower())

    def test_zero_args_non_tty_exits_2(self):
        """Zero args on non-TTY -> rc 2, run_tui not called, no input() blocking."""
        with patch('privacy_reclaim.cli.sys.stdin.isatty', return_value=False):
            with patch('privacy_reclaim.cli.sys.stdout.isatty', return_value=False):
                with patch('privacy_reclaim.cli.run_tui') as mock_tui:
                    with contextlib.redirect_stderr(io.StringIO()) as err:
                        return_code = main([], registry_dir=self.fixtures_dir)
        self.assertEqual(return_code, 2)
        mock_tui.assert_not_called()
        self.assertIn("error", err.getvalue().lower())

    def test_zero_args_no_profile_runs_onboarding_then_tui(self):
        """Zero args on TTY without profile -> prompt/save, then enter TUI."""
        profile_path = Path(self.tmpdir) / "profile.json"
        if profile_path.exists():
            profile_path.unlink()
        created = Profile(
            name="New Person",
            email="new.person@example.org",
        )
        with patch('privacy_reclaim.cli.sys.stdin.isatty', return_value=True):
            with patch('privacy_reclaim.cli.sys.stdout.isatty', return_value=True):
                with patch(
                    'privacy_reclaim.cli.prompt_profile',
                    return_value=created,
                ) as mock_prompt:
                    with patch(
                        'privacy_reclaim.cli.save_profile'
                    ) as mock_save:
                        with patch(
                            'privacy_reclaim.cli.run_tui', return_value=0
                        ) as mock_tui:
                            return_code = main(
                                [], registry_dir=self.fixtures_dir
                            )
        self.assertEqual(return_code, 0)
        mock_prompt.assert_called_once()
        mock_save.assert_called_once_with(created, Path(self.tmpdir))
        mock_tui.assert_called_once()
        args, _kwargs = mock_tui.call_args
        self.assertEqual(args[1].name, "New Person")

    def test_zero_args_no_profile_onboarding_cancel_exits_1(self):
        profile_path = Path(self.tmpdir) / "profile.json"
        if profile_path.exists():
            profile_path.unlink()
        for exc in (EOFError, KeyboardInterrupt, Exception):
            if exc is Exception:
                from privacy_reclaim.profile import ProfileError
                exc = ProfileError
            with self.subTest(exc=exc):
                with patch('privacy_reclaim.cli.sys.stdin.isatty', return_value=True):
                    with patch('privacy_reclaim.cli.sys.stdout.isatty', return_value=True):
                        with patch(
                            'privacy_reclaim.cli.prompt_profile',
                            side_effect=exc,
                        ):
                            with patch('privacy_reclaim.cli.run_tui') as mock_tui:
                                with contextlib.redirect_stderr(io.StringIO()) as err:
                                    return_code = main(
                                        [], registry_dir=self.fixtures_dir
                                    )
                self.assertEqual(return_code, 1)
                mock_tui.assert_not_called()
                self.assertIn("cancel", err.getvalue().lower())

    def test_zero_args_corrupt_registry_exits_1(self):
        """Zero args on TTY with corrupt se.json -> rc 1, no traceback."""
        bad_dir = Path(self.tmpdir) / "badreg_zero"
        bad_dir.mkdir()
        (bad_dir / "se.json").write_text("{not valid json", encoding="utf-8")
        with patch('privacy_reclaim.cli.sys.stdin.isatty', return_value=True):
            with patch('privacy_reclaim.cli.sys.stdout.isatty', return_value=True):
                with patch('privacy_reclaim.cli.run_tui') as mock_tui:
                    with contextlib.redirect_stderr(io.StringIO()) as err:
                        return_code = main([], registry_dir=bad_dir)
        self.assertEqual(return_code, 1)
        mock_tui.assert_not_called()
        self.assertIn("error", err.getvalue().lower())
        self.assertNotIn("Traceback", err.getvalue())


if __name__ == "__main__":
    unittest.main()