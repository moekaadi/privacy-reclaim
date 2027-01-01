"""Tests for the full-screen TUI (Home / Sweden / Guide / Profile)."""
import dataclasses
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).parent.parent))

from privacy_reclaim.mailer import SendResult
from privacy_reclaim.profile import Profile, load_profile, save_profile
from privacy_reclaim.registry import Pathway, load_registry
from privacy_reclaim.state import StateDB
from privacy_reclaim.tui import (
    has_verified_email,
    manual_pathway,
    mark_done,
    run_tui,
)

FIXTURES = Path(__file__).parent / "fixtures"


def make_service(sid, name, ptype="self_service", endpoint=None, verified=True):
    base = load_registry("SE", FIXTURES)[0]
    if endpoint is None:
        if ptype == "email":
            endpoint = f"gdpr@{sid}.example.org"
        else:
            endpoint = f"https://{sid}.example.org/remove"
    pw = Pathway(
        id="main",
        type=ptype,
        endpoint=endpoint,
        verified=verified,
        identity_required=[],
        steps=["Open the page", "Submit the form"],
        notes="",
        source_url="https://example.org/privacy",
        verified_date="2027-01-01",
    )
    return dataclasses.replace(
        base,
        id=sid,
        canonical_id=sid,
        display_name=name,
        website=f"https://{sid}.example.org",
        privacy_policy_url=f"https://{sid}.example.org/privacy",
        pathways=[pw],
    )


def scripted_input(values):
    items = list(values)

    def _input(prompt=""):
        if not items:
            raise EOFError
        return items.pop(0)

    return _input


class TestTUIHelpers(unittest.TestCase):
    def test_has_verified_email(self):
        self.assertTrue(has_verified_email(make_service("se-mail", "Mail", "email")))
        self.assertFalse(has_verified_email(make_service("se-unver", "Unver", "email", verified=False)))
        self.assertFalse(has_verified_email(make_service("se-man", "Man", "self_service")))

    def test_manual_pathway_prefers_self_service(self):
        base = make_service("se-both", "Both", "manual_form", "https://se-both.example.org/form")
        self_pw = Pathway(
            id="self",
            type="self_service",
            endpoint="https://se-both.example.org/self",
            verified=True,
            identity_required=[],
            steps=[],
            notes="",
            source_url="https://example.org/privacy",
            verified_date="2027-01-01",
        )
        svc = dataclasses.replace(base, pathways=[base.pathways[0], self_pw])
        self.assertEqual(manual_pathway(svc).endpoint, "https://se-both.example.org/self")
        email_only = make_service("se-e", "E", "email")
        self.assertIsNone(manual_pathway(email_only))


class TestTUI(unittest.TestCase):
    def setUp(self):
        self.tmpdir = tempfile.mkdtemp()
        self.state_dir = Path(self.tmpdir)
        self.profile = Profile(
            name="Anna Exempelsson",
            email="anna.exempelsson@example.com",
        )
        save_profile(self.profile, self.state_dir)
        self.db = StateDB(self.state_dir / "state.db")
        self.opened = []
        self.se_services = [
            make_service("se-hitta", "Hitta", "self_service"),
            make_service("se-eniro", "Eniro", "manual_form"),
            make_service("se-mrkoll", "Mrkoll", "self_service"),
            make_service("se-ratsit", "Ratsit", "email"),
            make_service("se-merinfo", "Merinfo", "email"),
        ]

    def tearDown(self):
        self.db.close()
        shutil.rmtree(self.tmpdir, ignore_errors=True)

    def _latest_state(self, service_id: str):
        rows = [
            row
            for row in self.db.history(self.profile.profile_id)
            if row["service_id"] == service_id
        ]
        return rows[-1]["state"] if rows else None

    def _run(self, keys, services=None, profile=None, input_fn=None, **kwargs):
        output = []
        key_iter = iter(keys)

        def next_key():
            try:
                return next(key_iter)
            except StopIteration:
                return "q"

        opts = dict(
            input_fn=input_fn if input_fn is not None else scripted_input([]),
            getpass_fn=lambda prompt="": "pw",
            open_fn=self.opened.append,
            read_key=next_key,
            write=output.append,
            sleep_fn=lambda seconds: None,
        )
        opts.update(kwargs)
        rc = run_tui(
            services if services is not None else self.se_services,
            profile if profile is not None else self.profile,
            self.db,
            state_dir=self.state_dir,
            **opts,
        )
        return rc, "".join(output)

    def test_home_content_on_quit(self):
        rc, output = self._run(["q"])
        self.assertEqual(rc, 0)
        self.assertIn("Moe", output)
        self.assertIn("not legal advice", output.lower())
        self.assertIn("Progress:", output)

    def test_tab_cycling_shows_manual_sweden_services(self):
        rc, output = self._run(["TAB", "q"])
        self.assertEqual(rc, 0)
        for name in ("Hitta", "Eniro", "Mrkoll"):
            self.assertIn(name, output)
        self.assertNotIn("Ratsit", output)
        self.assertNotIn("Merinfo", output)

    def test_enter_opens_guide_open_url_mark_done_and_back(self):
        rc, output = self._run(["RIGHT", "ENTER", "ENTER", "m", "ESC", "q"])
        self.assertEqual(rc, 0)
        self.assertEqual(
            self.opened, ["https://se-hitta.example.org/remove"]
        )
        self.assertEqual(self._latest_state("se-hitta"), "manual_done")
        self.assertIn("Opened", output)
        self.assertIn("Identity:", output)

    def test_mark_done_transitions(self):
        svc = make_service("se-sent", "Sent", "email")
        self.db.record_request(
            self.profile.profile_id, svc.id, "SE", "email",
            svc.pathways[0].endpoint, state="sent",
        )
        latest = {
            row["service_id"]: row
            for row in self.db.history(self.profile.profile_id)
        }
        messages = []
        mark_done(svc, self.profile, self.db, latest, messages.append)
        self.assertEqual(self._latest_state(svc.id), "removal_confirmed")
        self.assertIn("removal_confirmed", "".join(messages))

        svc2 = make_service("se-confirmed", "Confirmed", "self_service")
        self.db.record_request(
            self.profile.profile_id, svc2.id, "SE", "self_service",
            svc2.pathways[0].endpoint, state="removal_confirmed",
        )
        latest = {
            row["service_id"]: row
            for row in self.db.history(self.profile.profile_id)
        }
        messages = []
        mark_done(svc2, self.profile, self.db, latest, messages.append)
        self.assertEqual(self._latest_state(svc2.id), "removal_confirmed")
        self.assertIn("already", "".join(messages))

        # No row -> manual_required then manual_done.
        svc3 = make_service("se-new", "New", "self_service")
        messages = []
        mark_done(svc3, self.profile, self.db, {}, messages.append)
        self.assertEqual(self._latest_state(svc3.id), "manual_done")

        # Seeded manual_required -> manual_done.
        svc4 = make_service("se-manreq", "ManReq", "self_service")
        self.db.record_request(
            self.profile.profile_id, svc4.id, "SE", "self_service",
            svc4.pathways[0].endpoint, state="manual_required",
        )
        latest = {
            row["service_id"]: row
            for row in self.db.history(self.profile.profile_id)
        }
        messages = []
        mark_done(svc4, self.profile, self.db, latest, messages.append)
        self.assertEqual(self._latest_state(svc4.id), "manual_done")

    def test_profile_edit_saves_new_name(self):
        rc, output = self._run(
            ["RIGHT", "RIGHT", "RIGHT", "ENTER", "q"],
            input_fn=scripted_input(["Ny Namn"]),
        )
        self.assertEqual(rc, 0)
        saved = load_profile(self.state_dir)
        self.assertEqual(saved.name, "Ny Namn")
        self.assertEqual(saved.email, "anna.exempelsson@example.com")

    def test_profile_invalid_email_shows_error_and_keeps_saved(self):
        rc, output = self._run(
            ["RIGHT", "RIGHT", "RIGHT", "DOWN", "ENTER", "q"],
            input_fn=scripted_input(["not-an-email"]),
        )
        self.assertEqual(rc, 0)
        self.assertIn("Invalid", output)
        self.assertEqual(
            load_profile(self.state_dir).email, "anna.exempelsson@example.com"
        )

    def test_profile_invalid_birth_year_shows_error_and_keeps_saved(self):
        rc, output = self._run(
            ["RIGHT", "RIGHT", "RIGHT", "DOWN", "DOWN", "DOWN", "DOWN", "DOWN", "ENTER", "q"],
            input_fn=scripted_input(["abc"]),
        )
        self.assertEqual(rc, 0)
        self.assertIn("Invalid", output)
        self.assertIsNone(load_profile(self.state_dir).birth_year)

    def test_alternate_screen_enter_and_leave(self):
        rc, output = self._run(["q"])
        self.assertEqual(rc, 0)
        self.assertIn("\x1b[?1049h", output)
        self.assertIn("\x1b[?1049l", output)
        self.assertIn("\x1b[?25h", output)

    def test_read_key_eof_token_and_exceptions_return_zero(self):
        rc, _ = self._run([], read_key=lambda: "EOF")
        self.assertEqual(rc, 0)

        def raise_eof():
            raise EOFError

        rc, _ = self._run([], read_key=raise_eof)
        self.assertEqual(rc, 0)

        def raise_ki():
            raise KeyboardInterrupt

        rc, _ = self._run([], read_key=raise_ki)
        self.assertEqual(rc, 0)

    # --- Email tab (Task 3) ---

    def _write_settings(self):
        (self.state_dir / "settings.json").write_text(
            json.dumps(
                {
                    "host": "smtp.example.org",
                    "port": 587,
                    "username": "user",
                }
            ),
            encoding="utf-8",
        )

    @staticmethod
    def _last_frame(output):
        return output.split("\x1b[2J\x1b[H")[-1]

    def _email_tab_keys(self, *rest):
        return ["RIGHT", "RIGHT", *rest, "q"]

    def test_email_tab_lists_verified_email_services(self):
        rc, output = self._run(self._email_tab_keys())
        self.assertEqual(rc, 0)
        frame = self._last_frame(output)
        self.assertIn("Ratsit", frame)
        self.assertIn("Merinfo", frame)
        self.assertNotIn("Hitta", frame)
        self.assertNotIn("Eniro", frame)

    def test_space_toggles_only_never_sends(self):
        with patch("privacy_reclaim.workflow.send_message") as mock_send:
            rc, output = self._run(self._email_tab_keys("SPACE"))
        self.assertEqual(rc, 0)
        mock_send.assert_not_called()
        frame = self._last_frame(output)
        ratsit = next(line for line in frame.splitlines() if "Ratsit" in line)
        merinfo = next(line for line in frame.splitlines() if "Merinfo" in line)
        self.assertIn("[x]", ratsit)
        self.assertIn("[ ]", merinfo)
        self.assertNotIn("Type SEND", output)
        self.assertEqual(self.db.history(self.profile.profile_id), [])

    def test_s_with_none_selected_shows_hint(self):
        rc, output = self._run(self._email_tab_keys("s"))
        self.assertEqual(rc, 0)
        self.assertIn("No services selected (Space toggles)", output)

    def test_s_with_spaced_send_sends_nothing(self):
        self._write_settings()
        with patch("privacy_reclaim.workflow.send_message") as mock_send:
            rc, output = self._run(
                self._email_tab_keys("SPACE", "s"),
                input_fn=scripted_input(["SEND "]),
            )
        self.assertEqual(rc, 0)
        mock_send.assert_not_called()
        self.assertIn("To: gdpr@se-ratsit.example.org", output)
        self.assertEqual(self.db.history(self.profile.profile_id), [])

    def test_exact_send_sends_only_checked_service(self):
        self._write_settings()
        with patch(
            "privacy_reclaim.workflow.send_message",
            return_value=SendResult("sent", ""),
        ) as mock_send:
            rc, output = self._run(
                self._email_tab_keys("SPACE", "s"),
                input_fn=scripted_input(["SEND"]),
            )
        self.assertEqual(rc, 0)
        self.assertEqual(mock_send.call_count, 1)
        sent_message = mock_send.call_args[0][2]
        self.assertEqual(sent_message["To"], "gdpr@se-ratsit.example.org")
        rows = self.db.history(self.profile.profile_id)
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["service_id"], "se-ratsit")
        self.assertEqual(rows[0]["state"], "sent")
        self.assertIn("1 sent, 0 uncertain, 0 failed", output)
        import sqlite3

        conn = sqlite3.connect(str(self.state_dir / "state.db"))
        count = conn.execute("SELECT COUNT(*) FROM send_log").fetchone()[0]
        conn.close()
        self.assertEqual(count, 1)

    def test_second_s_same_service_handled_by_dedup_with_message(self):
        self._write_settings()
        with patch(
            "privacy_reclaim.workflow.send_message",
            return_value=SendResult("sent", ""),
        ) as mock_send:
            rc1, _ = self._run(
                self._email_tab_keys("SPACE", "s"),
                input_fn=scripted_input(["SEND"]),
            )
            self.assertEqual(rc1, 0)
            self.assertEqual(mock_send.call_count, 1)
            rc2, output2 = self._run(
                self._email_tab_keys("SPACE", "s"),
                input_fn=scripted_input([]),
            )
        self.assertEqual(rc2, 0)
        self.assertEqual(mock_send.call_count, 1)
        self.assertIn("duplicate", output2)

    def test_invalid_smtp_port_returns_error_without_execute(self):
        (self.state_dir / "settings.json").write_text(
            json.dumps(
                {
                    "host": "smtp.example.org",
                    "port": "not-a-number",
                    "username": "user",
                }
            ),
            encoding="utf-8",
        )
        with patch("privacy_reclaim.tui.execute_email") as mock_exec:
            rc, output = self._run(
                self._email_tab_keys("SPACE", "s"),
                input_fn=scripted_input(["SEND"]),
            )
        self.assertEqual(rc, 0)
        mock_exec.assert_not_called()
        self.assertIn("error: invalid SMTP port", output)
        self.assertEqual(self.db.history(self.profile.profile_id), [])

    def test_exception_restores_terminal(self):
        output = []

        def boom():
            raise RuntimeError("boom")

        with self.assertRaises(RuntimeError):
            run_tui(
                self.se_services,
                self.profile,
                self.db,
                state_dir=self.state_dir,
                input_fn=scripted_input([]),
                getpass_fn=lambda prompt="": "pw",
                open_fn=self.opened.append,
                read_key=boom,
                write=output.append,
                sleep_fn=lambda seconds: None,
            )
        joined = "".join(output)
        self.assertIn("\x1b[?1049l", joined)
        self.assertIn("\x1b[?25h", joined)


if __name__ == "__main__":
    unittest.main()
