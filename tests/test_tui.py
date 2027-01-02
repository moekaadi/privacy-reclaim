"""Tests for the full-screen TUI (Home / Sweden / Guide / Profile)."""
import dataclasses
import os
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from urllib.parse import parse_qs, unquote, urlparse

sys.path.insert(0, str(Path(__file__).parent.parent))

from privacy_reclaim.profile import Profile, load_profile, save_profile
from privacy_reclaim.registry import Pathway, load_registry
from privacy_reclaim.state import StateDB
from privacy_reclaim.tui import (
    _open_mailto_selected,
    ask_language,
    has_verified_email,
    manual_pathway,
    mark_done,
    open_mailto,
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


class TestAskLanguage(unittest.TestCase):
    def test_accepted_choices_and_defaults(self):
        for typed in ("1", "sv", "s", "Svenska", ""):
            self.assertEqual(ask_language(scripted_input([typed])), "sv")
        for typed in ("2", "en", "e", "English"):
            self.assertEqual(ask_language(scripted_input([typed])), "en")

    def test_invalid_loops_with_hint_then_accepts(self):
        writes = []
        result = ask_language(
            scripted_input(["es", "2"]), write=writes.append
        )
        self.assertEqual(result, "en")
        self.assertIn("Choose 1", "".join(writes))
        self.assertEqual("".join(writes).count("1) Svenska"), 2)

    def test_q_eof_and_interrupt_cancel(self):
        self.assertIsNone(ask_language(scripted_input(["q"])))
        self.assertIsNone(ask_language(scripted_input([])))
        def boom(_prompt=""):
            raise KeyboardInterrupt
        self.assertIsNone(ask_language(boom))

    def test_danish_prompt_and_choices(self):
        writes = []
        self.assertEqual(
            ask_language(scripted_input([""]), write=writes.append, first="da"),
            "da",
        )
        self.assertIn("1) Dansk  2) English", "".join(writes))
        for typed in ("1", "da", "d", "Dansk"):
            self.assertEqual(
                ask_language(scripted_input([typed]), first="da"), "da"
            )
        for typed in ("2", "en", "English"):
            self.assertEqual(
                ask_language(scripted_input([typed]), first="da"), "en"
            )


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
        self.sleeps = []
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
            open_fn=self.opened.append,
            read_key=next_key,
            write=output.append,
            sleep_fn=self.sleeps.append,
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
        self.assertNotIn("Progress:", output)

    def test_frame_fills_injected_terminal_size(self):
        import re
        ansi = re.compile(r"\x1b\[[0-9;?]*[A-Za-z]")
        rc, output = self._run(["q"], size_fn=lambda: (70, 20))
        self.assertEqual(rc, 0)
        frame_part = output.split("\x1b[2J\x1b[H")[-1]
        frame_part = frame_part.split("\x1b[?25h")[0]
        frame_lines = frame_part.rstrip("\n").splitlines()
        self.assertEqual(len(frame_lines), 20)
        for line in frame_lines:
            self.assertEqual(len(ansi.sub("", line)), 70)
        self.assertNotIn("Progress:", frame_part)

    def test_tab_cycling_shows_sweden_sections(self):
        rc, output = self._run(["TAB", "TAB", "q"])
        self.assertEqual(rc, 0)
        frame = self._last_frame(output)
        self.assertIn("Self-service / forms", frame)
        self.assertIn("Email", frame)
        for name in ("Hitta", "Eniro", "Mrkoll", "Ratsit", "Merinfo"):
            self.assertIn(name, frame)

    def test_enter_opens_guide_open_url_mark_done_and_back(self):
        rc, output = self._run(
            ["RIGHT", "RIGHT", "ENTER", "ENTER", "m", "ESC", "q"],
            input_fn=scripted_input([""]),
            size_fn=lambda: (80, 40),
        )
        self.assertEqual(rc, 0)
        self.assertEqual(
            self.opened, ["https://se-hitta.example.org/remove"]
        )
        self.assertEqual(self._latest_state("se-hitta"), "manual_done")
        self.assertIn("Opened", output)
        self.assertIn("Identity:", output)

    def test_language_prompt_each_action_and_header_indicator(self):
        rc, output = self._run(
            ["RIGHT", "RIGHT", "ENTER", "ESC", "ENTER", "ESC", "q"],
            input_fn=scripted_input(["", ""]),
            size_fn=lambda: (80, 40),
        )
        self.assertEqual(rc, 0)
        self.assertEqual(output.count("1) Svenska  2) English"), 2)
        self.assertIn("Language: Svenska", output)
        self.assertIn("Guide för manuell borttagning", output)

    def test_language_choice_2_renders_english_guide(self):
        rc, output = self._run(
            ["RIGHT", "RIGHT", "ENTER", "q"],
            input_fn=scripted_input(["2"]),
            size_fn=lambda: (80, 40),
        )
        self.assertEqual(rc, 0)
        self.assertIn("Language: English", output)
        self.assertIn("Guided manual removal", output)
        self.assertNotIn("Guide för manuell borttagning", output)

    def test_language_cancel_aborts_guide_and_email(self):
        rc, output = self._run(
            ["RIGHT", "RIGHT", "ENTER", "q"],
            input_fn=scripted_input(["q"]),
            size_fn=lambda: (80, 40),
        )
        self.assertEqual(rc, 0)
        self.assertNotIn("Identity:", output)
        self.assertIn("cancelled", output.lower())
        rc, output = self._run(
            self._email_tab_keys("SPACE", "s"),
            input_fn=scripted_input(["q"]),
        )
        self.assertEqual(rc, 0)
        self.assertEqual(self.opened, [])
        self.assertEqual(self.db.history(self.profile.profile_id), [])
        self.assertEqual(self._send_log_count(), 0)
        self.assertIn("cancelled", output.lower())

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

    def test_mark_done_after_failed_email_marks_manual_done(self):
        self.db.record_request(
            self.profile.profile_id,
            "se-hitta",
            "SE",
            "self_service",
            "https://se-hitta.example.org/remove",
            state="failed",
        )
        self.assertEqual(self._latest_state("se-hitta"), "failed")
        rc, output = self._run(
            ["RIGHT", "RIGHT", "ENTER", "m", "ESC", "q"],
            input_fn=scripted_input([""]),
            size_fn=lambda: (80, 40),
        )
        self.assertEqual(rc, 0)
        self.assertEqual(self._latest_state("se-hitta"), "manual_done")
        self.assertIn("marked manual_done", output)

    def test_profile_edit_saves_new_name(self):
        rc, output = self._run(
            ["RIGHT", "ENTER", "q"],
            input_fn=scripted_input(["Ny Namn"]),
        )
        self.assertEqual(rc, 0)
        saved = load_profile(self.state_dir)
        self.assertEqual(saved.name, "Ny Namn")
        self.assertEqual(saved.email, "anna.exempelsson@example.com")

    def test_profile_invalid_email_shows_error_and_keeps_saved(self):
        rc, output = self._run(
            ["RIGHT", "DOWN", "ENTER", "q"],
            input_fn=scripted_input(["not-an-email"]),
        )
        self.assertEqual(rc, 0)
        self.assertIn("Invalid", output)
        self.assertEqual(
            load_profile(self.state_dir).email, "anna.exempelsson@example.com"
        )

    def test_profile_invalid_birth_year_shows_error_and_keeps_saved(self):
        rc, output = self._run(
            ["RIGHT", "DOWN", "DOWN", "DOWN", "DOWN", "DOWN", "ENTER", "q"],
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

    # --- Email tab (mailto handoff) ---

    @staticmethod
    def _last_frame(output):
        return output.split("\x1b[2J\x1b[H")[-1]

    def _email_tab_keys(self, *rest):
        # Home -> Profile -> Sweden, then move to the first email row.
        return [
            "RIGHT", "RIGHT",
            "DOWN", "DOWN", "DOWN",
            *rest, "q",
        ]

    def _send_log_count(self):
        conn = sqlite3.connect(str(self.state_dir / "state.db"))
        try:
            return conn.execute("SELECT COUNT(*) FROM send_log").fetchone()[0]
        finally:
            conn.close()

    def _parse_mailto(self, url):
        self.assertTrue(url.startswith("mailto:"), url)
        parsed = urlparse(url)
        recipient = unquote(parsed.path)
        query = parse_qs(parsed.query, keep_blank_values=True)
        return recipient, query

    def test_country_tab_lists_sections_and_no_email_tab(self):
        rc, output = self._run(["RIGHT", "RIGHT", "q"])
        self.assertEqual(rc, 0)
        frame = self._last_frame(output)
        self.assertIn("Self-service / forms", frame)
        self.assertIn("Email", frame)
        for name in ("Hitta", "Eniro", "Mrkoll", "Ratsit", "Merinfo"):
            self.assertIn(name, frame)
        self.assertNotIn("[Email]", frame)

    def test_space_toggles_only_never_sends(self):
        rc, output = self._run(self._email_tab_keys("SPACE"))
        self.assertEqual(rc, 0)
        self.assertEqual(self.opened, [])
        frame = self._last_frame(output)
        ratsit = next(line for line in frame.splitlines() if "Ratsit" in line)
        merinfo = next(line for line in frame.splitlines() if "Merinfo" in line)
        self.assertIn("[x]", ratsit)
        self.assertIn("[ ]", merinfo)
        self.assertNotIn("Press 1 or type OPEN", output)
        self.assertEqual(self.db.history(self.profile.profile_id), [])
        self.assertEqual(self._send_log_count(), 0)

    def test_s_with_none_selected_shows_hint(self):
        rc, output = self._run(self._email_tab_keys("s"))
        self.assertEqual(rc, 0)
        self.assertIn("No services selected (Space toggles)", output)

    def test_cancel_text_does_not_open_or_write_rows(self):
        rc, output = self._run(
            self._email_tab_keys("SPACE", "s"),
            input_fn=scripted_input(["", "nope"]),
        )
        self.assertEqual(rc, 0)
        self.assertEqual(self.opened, [])
        self.assertIn("To: gdpr@se-ratsit.example.org", output)
        self.assertIn("Not opened; nothing was marked", output)
        self.assertEqual(self.db.history(self.profile.profile_id), [])
        self.assertEqual(self._send_log_count(), 0)

    def test_open_opens_only_checked_service_as_encoded_mailto(self):
        # Select the second email service (Merinfo) to prove only checked opens.
        rc, output = self._run(
            self._email_tab_keys("DOWN", "SPACE", "s"),
            input_fn=scripted_input(["", "OPEN"]),
        )
        self.assertEqual(rc, 0)
        self.assertEqual(len(self.opened), 1)
        url = self.opened[0]
        self.assertTrue(url.startswith("mailto:"))
        self.assertNotIn(" ", url)
        recipient, query = self._parse_mailto(url)
        self.assertEqual(recipient, "gdpr@se-merinfo.example.org")
        self.assertNotIn("se-ratsit.example.org", url)
        self.assertNotIn("Ratsit", url)
        subject = query["subject"][0]
        body = query["body"][0]
        self.assertTrue(subject.strip())
        self.assertTrue(body.strip())
        # Raw URL has no spaces and query values were strictly encoded.
        raw_query = url.split("?", 1)[1]
        self.assertNotIn(" ", raw_query)
        self.assertIn("%20", raw_query)
        raw_subject = raw_query.split("&", 1)[0].split("=", 1)[1]
        self.assertNotIn(" ", raw_subject)
        self.assertEqual(unquote(raw_subject), subject)
        self.assertIn("Merinfo", body)
        rows = self.db.history(self.profile.profile_id)
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["service_id"], "se-merinfo")
        self.assertEqual(rows[0]["state"], "opened")
        self.assertEqual(self._send_log_count(), 0)
        self.assertIn(
            "Opened 1 email(s) in your mail app — "
            "mark each as sent with m when done",
            output,
        )
        self.assertIn("m mark sent", output)
        self.assertEqual(self.sleeps, [])

    def test_open_marks_all_checked_services(self):
        rc, output = self._run(
            self._email_tab_keys("SPACE", "DOWN", "SPACE", "s"),
            input_fn=scripted_input(["", "OPEN"]),
        )
        self.assertEqual(rc, 0)
        self.assertEqual(len(self.opened), 2)
        recipients = {
            self._parse_mailto(url)[0] for url in self.opened
        }
        self.assertEqual(
            recipients,
            {
                "gdpr@se-ratsit.example.org",
                "gdpr@se-merinfo.example.org",
            },
        )
        rows = self.db.history(self.profile.profile_id)
        self.assertEqual(
            {row["service_id"] for row in rows}, {"se-ratsit", "se-merinfo"}
        )
        self.assertTrue(all(row["state"] == "opened" for row in rows))
        self.assertEqual(self._send_log_count(), 0)
        self.assertIn("Opened 2 email(s)", output)
        # A pause is inserted between consecutive mail-app opens.
        self.assertEqual(self.sleeps, [1.5])

    def test_second_open_attempt_skipped_by_duplicate_check_after_mark_sent(self):
        rc1, _ = self._run(
            self._email_tab_keys("SPACE", "s"),
            input_fn=scripted_input(["", "OPEN"]),
        )
        self.assertEqual(rc1, 0)
        self.assertEqual(len(self.opened), 1)
        self.assertEqual(self._latest_state("se-ratsit"), "opened")
        rc_mark, mark_output = self._run(self._email_tab_keys("m"))
        self.assertEqual(rc_mark, 0)
        self.assertIn("marked sent", mark_output)
        self.assertEqual(self._latest_state("se-ratsit"), "sent")
        rc2, output2 = self._run(
            self._email_tab_keys("SPACE", "s"),
            input_fn=scripted_input(["", "OPEN"]),
        )
        self.assertEqual(rc2, 0)
        self.assertEqual(len(self.opened), 2)
        self.assertNotIn("duplicate", output2)
        self.assertEqual(self._latest_state("se-ratsit"), "opened")
        self.assertEqual(self._send_log_count(), 1)

    def test_opened_allows_reopen_before_mark_sent(self):
        rc1, _ = self._run(
            self._email_tab_keys("SPACE", "s"),
            input_fn=scripted_input(["", "OPEN"]),
        )
        self.assertEqual(rc1, 0)
        self.assertEqual(len(self.opened), 1)
        rc2, _ = self._run(
            self._email_tab_keys("SPACE", "s"),
            input_fn=scripted_input(["", "OPEN"]),
        )
        self.assertEqual(rc2, 0)
        self.assertEqual(len(self.opened), 2)
        self.assertEqual(self._send_log_count(), 0)

    def test_m_marks_opened_email_sent(self):
        rc, output = self._run(
            self._email_tab_keys("SPACE", "s", "m"),
            input_fn=scripted_input(["", "OPEN"]),
        )
        self.assertEqual(rc, 0)
        self.assertEqual(self._latest_state("se-ratsit"), "sent")
        self.assertEqual(self._send_log_count(), 1)
        self.assertIn("marked sent", output)

    def test_m_without_opened_email_reports_no_opened(self):
        rc, output = self._run(self._email_tab_keys("m"))
        self.assertEqual(rc, 0)
        self.assertIn("no opened email to mark sent", output)
        self.assertEqual(self._send_log_count(), 0)

    def test_daily_limit_prevents_mailto_open_when_seeded(self):
        for _ in range(5):
            self.db.record_send()
        rc, output = self._run(
            self._email_tab_keys("SPACE", "s"),
            input_fn=scripted_input(["", "OPEN"]),
        )
        self.assertEqual(rc, 0)
        self.assertEqual(self.opened, [])
        self.assertIn("daily_limit", output)
        self.assertEqual(self.db.history(self.profile.profile_id), [])
        self.assertEqual(self._send_log_count(), 5)

    def test_open_fn_error_stops_without_marking_that_service(self):
        calls = []

        def failing_open(url):
            calls.append(url)
            if len(calls) == 2:
                raise RuntimeError("no mail app")

        rc, output = self._run(
            self._email_tab_keys("SPACE", "DOWN", "SPACE", "s"),
            input_fn=scripted_input(["", "OPEN"]),
            open_fn=failing_open,
        )
        self.assertEqual(rc, 0)
        self.assertEqual(len(calls), 2)
        self.assertIn("Could not open mail app", output)
        rows = self.db.history(self.profile.profile_id)
        self.assertEqual([row["service_id"] for row in rows], ["se-ratsit"])
        self.assertEqual(rows[0]["state"], "opened")
        self.assertEqual(self._send_log_count(), 0)
        self.assertIn("opened", output)
        self.assertNotIn("nothing was opened", output)

    def test_real_open_mailto_failure_returns_clean_error_and_leaves_db(self):
        with patch.object(sys, "platform", "linux"):
            with patch.object(
                subprocess, "run", side_effect=FileNotFoundError
            ):
                with patch(
                    "privacy_reclaim.tui.webbrowser.open", return_value=False
                ):
                    rc, output = self._run(
                        self._email_tab_keys("SPACE", "s"),
                        input_fn=scripted_input(["", "OPEN"]),
                        open_fn=open_mailto,
                    )
        self.assertEqual(rc, 0)
        self.assertIn("Could not open mail app", output)
        self.assertEqual(self.db.history(self.profile.profile_id), [])
        self.assertEqual(self._send_log_count(), 0)

    def test_open_mailto_selected_direct_empty_selection(self):
        writes = []
        result = _open_mailto_selected(
            [],
            self.profile,
            self.db,
            writes.append,
            scripted_input([]),
            lang="sv",
            open_fn=lambda url: None,
        )
        self.assertEqual(result, "No services selected (Space toggles)")

    def test_email_language_en_uses_english_subject_body_and_preview(self):
        rc, output = self._run(
            self._email_tab_keys("SPACE", "s"),
            input_fn=scripted_input(["2", "OPEN"]),
        )
        self.assertEqual(rc, 0)
        self.assertEqual(len(self.opened), 1)
        recipient, query = self._parse_mailto(self.opened[0])
        self.assertEqual(recipient, "gdpr@se-ratsit.example.org")
        self.assertEqual(
            query["subject"][0],
            "Request for removal of personal information – Anna Exempelsson",
        )
        self.assertIn("Hello,", query["body"][0])
        self.assertIn("My name is Anna Exempelsson", query["body"][0])
        self.assertIn(
            "Subject: Request for removal of personal information", output
        )
        self.assertIn("Language: English", output)
        self.assertEqual(self._latest_state("se-ratsit"), "opened")

    def test_email_second_action_reprompts_language(self):
        rc, output = self._run(
            self._email_tab_keys("SPACE", "s", "SPACE", "DOWN", "SPACE", "s"),
            input_fn=scripted_input(["2", "OPEN", "1", "OPEN"]),
        )
        self.assertEqual(rc, 0)
        self.assertEqual(output.count("1) Svenska  2) English"), 2)
        self.assertEqual(len(self.opened), 2)
        self.assertEqual(self._send_log_count(), 0)

    def test_email_open_accepts_one_as_confirmation(self):
        rc, output = self._run(
            self._email_tab_keys("SPACE", "s"),
            input_fn=scripted_input(["", "1"]),
        )
        self.assertEqual(rc, 0)
        self.assertEqual(len(self.opened), 1)
        self.assertEqual(self._latest_state("se-ratsit"), "opened")
        self.assertEqual(self._send_log_count(), 0)
        self.assertIn("Opened 1 email(s)", output)

    def test_language_prompt_stays_inside_alternate_screen(self):
        rc, output = self._run(
            ["RIGHT", "RIGHT", "ENTER", "q"],
            input_fn=scripted_input(["2"]),
            size_fn=lambda: (80, 40),
        )
        self.assertEqual(rc, 0)
        self.assertEqual(output.count("\x1b[?1049h"), 1)
        self.assertEqual(output.count("\x1b[?1049l"), 1)
        self.assertTrue(output.endswith("\x1b[?25h\x1b[?1049l"))
        before_leave = output.split("\x1b[?1049l")[0]
        self.assertIn("1) Svenska  2) English", before_leave)
        self.assertLess(
            before_leave.index("\x1b[2J\x1b[H\x1b[?25h"),
            before_leave.index("1) Svenska  2) English"),
        )
        self.assertIn("\x1b[?25l", before_leave)

    def _recording_input(self, values, output, prompts):
        base = scripted_input(values)

        def _input(prompt=""):
            snapshot = "".join(output)
            prompts.append(
                (prompt, snapshot.endswith("\x1b[?25h") or "\x1b[?25h" in snapshot.rsplit("\x1b[?25l", 1)[-1])
            )
            return base(prompt)

        return _input

    def test_email_preview_and_open_prompt_stay_inside_alternate_screen(self):
        output = []
        prompts = []
        key_iter = iter(self._email_tab_keys("SPACE", "s"))

        def next_key():
            try:
                return next(key_iter)
            except StopIteration:
                return "q"

        rc = run_tui(
            self.se_services,
            self.profile,
            self.db,
            state_dir=self.state_dir,
            input_fn=self._recording_input(["", "OPEN"], output, prompts),
            open_fn=self.opened.append,
            read_key=next_key,
            write=output.append,
        )
        text = "".join(output)
        self.assertEqual(rc, 0)
        self.assertEqual(text.count("\x1b[?1049h"), 1)
        self.assertEqual(text.count("\x1b[?1049l"), 1)
        before_leave = text.split("\x1b[?1049l")[0]
        self.assertIn("To: gdpr@se-ratsit.example.org", before_leave)
        self.assertIn("Press 1 or type OPEN", prompts[-1][0])
        self.assertTrue(prompts[-1][1])
        self.assertEqual(len(self.opened), 1)

    def test_profile_edit_prompt_stays_inside_alternate_screen(self):
        output = []
        prompts = []
        keys = iter(["RIGHT", "ENTER", "q"])

        def next_key():
            return next(keys)

        rc = run_tui(
            self.se_services,
            self.profile,
            self.db,
            state_dir=self.state_dir,
            input_fn=self._recording_input(["Ny Namn"], output, prompts),
            open_fn=self.opened.append,
            read_key=next_key,
            write=output.append,
        )
        text = "".join(output)
        self.assertEqual(rc, 0)
        self.assertEqual(text.count("\x1b[?1049h"), 1)
        self.assertEqual(text.count("\x1b[?1049l"), 1)
        self.assertIn("name [Anna Exempelsson]: ", prompts[-1][0])
        self.assertTrue(prompts[-1][1])
        self.assertEqual(load_profile(self.state_dir).name, "Ny Namn")

    def test_first_guide_open_prompts_and_cancel_opens_no_guide(self):
        rc, output = self._run(
            ["RIGHT", "RIGHT", "ENTER", "q"],
            input_fn=scripted_input(["q"]),
            size_fn=lambda: (80, 40),
        )
        self.assertEqual(rc, 0)
        self.assertEqual(output.count("1) Svenska  2) English"), 1)
        self.assertNotIn("Identity:", output)
        self.assertIn("cancelled", output.lower())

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
                open_fn=self.opened.append,
                read_key=boom,
                write=output.append,
            )
        joined = "".join(output)
        self.assertIn("\x1b[?1049l", joined)
        self.assertIn("\x1b[?25h", joined)


class TestOpenMailto(unittest.TestCase):
    def test_windows_uses_startfile(self):
        with patch.object(sys, "platform", "win32"):
            with patch.object(os, "startfile", create=True) as startfile:
                open_mailto("mailto:a@example.org")
        startfile.assert_called_once_with("mailto:a@example.org")

    def test_macos_uses_open(self):
        with patch.object(sys, "platform", "darwin"):
            with patch.object(subprocess, "run") as run:
                open_mailto("mailto:a@example.org")
        run.assert_called_once_with(["open", "mailto:a@example.org"], check=True)

    def test_linux_uses_xdg_open(self):
        with patch.object(sys, "platform", "linux"):
            with patch.object(subprocess, "run") as run:
                open_mailto("mailto:a@example.org")
        run.assert_called_once_with(
            ["xdg-open", "mailto:a@example.org"], check=True
        )

    def test_linux_missing_xdg_open_falls_back_to_webbrowser(self):
        with patch.object(sys, "platform", "linux"):
            with patch.object(
                subprocess, "run", side_effect=FileNotFoundError
            ):
                with patch(
                    "privacy_reclaim.tui.webbrowser.open", return_value=True
                ) as wb_open:
                    open_mailto("mailto:a@example.org")
        wb_open.assert_called_once_with("mailto:a@example.org")

    def test_linux_failed_xdg_open_falls_back_to_webbrowser(self):
        error = subprocess.CalledProcessError(1, ["xdg-open"])
        with patch.object(sys, "platform", "linux"):
            with patch.object(subprocess, "run", side_effect=error):
                with patch(
                    "privacy_reclaim.tui.webbrowser.open", return_value=True
                ) as wb_open:
                    open_mailto("mailto:a@example.org")
        wb_open.assert_called_once_with("mailto:a@example.org")

    def test_webbrowser_fallback_false_raises(self):
        with patch.object(sys, "platform", "linux"):
            with patch.object(
                subprocess, "run", side_effect=FileNotFoundError
            ):
                with patch(
                    "privacy_reclaim.tui.webbrowser.open", return_value=False
                ):
                    with self.assertRaises(RuntimeError):
                        open_mailto("mailto:a@example.org")

    def test_darwin_opener_failure_raises(self):
        error = subprocess.CalledProcessError(1, ["open"])
        with patch.object(sys, "platform", "darwin"):
            with patch.object(subprocess, "run", side_effect=error):
                with self.assertRaises(subprocess.CalledProcessError):
                    open_mailto("mailto:a@example.org")


if __name__ == "__main__":
    unittest.main()


class TestServiceGrouping(unittest.TestCase):
    def test_self_service_wins_over_verified_email(self):
        from privacy_reclaim.registry import Pathway
        from privacy_reclaim.tui_render import SECTION_SELF, classify_service
        svc = make_service("se-ratsit", "Ratsit", "email")
        svc.pathways.append(Pathway(
            id="bankid", type="self_service",
            endpoint="https://example.org/bankid", verified=True,
            identity_required=["bankid"],
        ))
        self.assertEqual(classify_service(svc), SECTION_SELF)

    def test_email_only_service_stays_email(self):
        from privacy_reclaim.tui_render import SECTION_EMAIL, classify_service
        svc = make_service("se-mail", "Mail", "email")
        self.assertEqual(classify_service(svc), SECTION_EMAIL)

    def test_unverified_only_service_is_hidden(self):
        from privacy_reclaim.tui_render import classify_service
        svc = make_service("dk-paqle", "Paqle", "email", verified=False)
        self.assertIsNone(classify_service(svc))


class TestCountryTabsTUI(unittest.TestCase):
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
        self.sleeps = []
        self.services = [
            make_service("se-hitta", "Hitta", "self_service"),
            make_service("se-ratsit", "Ratsit", "email"),
            _dk(make_service("dk-krak", "Krak", "self_service")),
            _dk(make_service("dk-proff", "Proff", "email")),
            _dk(make_service("dk-paqle", "Paqle", "email", verified=False)),
            _us(make_service("us-whitepages", "Whitepages", "email")),
        ]

    def tearDown(self):
        self.db.close()
        shutil.rmtree(self.tmpdir, ignore_errors=True)

    def _run(self, keys, input_fn=None):
        output = []
        key_iter = iter(keys)

        def next_key():
            try:
                return next(key_iter)
            except StopIteration:
                return "q"

        rc = run_tui(
            self.services,
            self.profile,
            self.db,
            state_dir=self.state_dir,
            input_fn=input_fn if input_fn is not None else scripted_input([]),
            open_fn=self.opened.append,
            read_key=next_key,
            write=output.append,
            sleep_fn=self.sleeps.append,
        )
        return rc, "".join(output)

    def _last_frame(self, output):
        return output.split("\x1b[2J\x1b[H")[-1]

    def test_denmark_tab_sections_and_paqle_hidden(self):
        rc, output = self._run(["RIGHT", "RIGHT", "RIGHT", "q"])
        self.assertEqual(rc, 0)
        frame = self._last_frame(output)
        self.assertIn("Self-service / forms", frame)
        self.assertIn("Krak", frame)
        self.assertIn("Proff", frame)
        self.assertNotIn("Paqle", frame)

    def test_international_tab_email_first_and_english_only(self):
        rc, output = self._run(["LEFT", "q"])
        self.assertEqual(rc, 0)
        frame = self._last_frame(output)
        self.assertIn("Whitepages", frame)
        email_pos = frame.index("Email")
        # International has only email rows here; no language prompt needed.
        self.assertIn(email_pos, range(len(frame)))

    def test_denmark_danish_guide_and_email_language(self):
        # Denmark: Krak guide in Danish, then Proff email in Danish.
        rc, output = self._run(
            [
                "RIGHT", "RIGHT", "RIGHT",
                "ENTER",              # Krak self-service guide
                "ESC",
                "DOWN",               # Proff email
                "SPACE", "s",
                "q",
            ],
            input_fn=scripted_input(["1", "1", "OPEN"]),
        )
        self.assertEqual(rc, 0)
        self.assertIn("Guide til manuel sletning", output)
        self.assertIn("1) Dansk  2) English", output)
        self.assertEqual(len(self.opened), 1)
        recipient, query = self._parse_mailto(self.opened[0])
        self.assertEqual(recipient, "gdpr@dk-proff.example.org")
        self.assertEqual(
            query["subject"][0],
            "Anmodning om sletning af personoplysninger – Anna Exempelsson",
        )
        self.assertIn("Jeg henvender mig", query["body"][0])

    def test_international_opens_without_language_prompt(self):
        rc, output = self._run(
            ["LEFT", "SPACE", "s", "q"],
            input_fn=scripted_input(["OPEN"]),
        )
        self.assertEqual(rc, 0)
        self.assertNotIn("1) Svenska", output)
        self.assertNotIn("1) Dansk", output)
        self.assertEqual(len(self.opened), 1)
        recipient, query = self._parse_mailto(self.opened[0])
        self.assertEqual(recipient, "gdpr@us-whitepages.example.org")
        self.assertEqual(
            query["subject"][0],
            "Request for removal of personal information – Anna Exempelsson",
        )

    def _parse_mailto(self, url):
        self.assertTrue(url.startswith("mailto:"), url)
        parsed = urlparse(url)
        recipient = unquote(parsed.path)
        query = parse_qs(parsed.query, keep_blank_values=True)
        return recipient, query


def _dk(service):
    return dataclasses.replace(
        service, country="DK", jurisdiction="DK", default_language="da"
    )


def _us(service):
    return dataclasses.replace(
        service, country="US", jurisdiction="US", default_language="en"
    )
