"""Tests for the interactive Swedish checklist menu."""
import sys
import unittest
import tempfile
import shutil
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).parent.parent))

from privacy_reclaim.registry import Pathway, Service, load_registry
from privacy_reclaim.profile import Profile
from privacy_reclaim.state import StateDB
from privacy_reclaim.menu import (
    DONE_STATES,
    _removal_url,
    run_menu,
)


def _make_service(sid: str, pathways: list[Pathway], status: str = "active") -> Service:
    return Service(
        id=sid,
        canonical_id=sid,
        display_name=f"Service {sid}",
        country="SE",
        website=f"https://{sid}.example.org",
        privacy_policy_url=f"https://{sid}.example.org/privacy",
        company_name=f"Company {sid}",
        company_group="Example Group",
        aliases=[],
        pathways=pathways,
        rights=["gdpr-art-17"],
        jurisdiction="SE",
        default_language="sv",
        limitations=["Fictitious."],
        sources=[
            {"url": f"https://{sid}.example.org/privacy", "date": "2027-01-01"}
        ],
        last_verified="2027-01-01",
        status=status,
    )


def _pathway(pid: str, ptype: str, endpoint: str) -> Pathway:
    return Pathway(
        id=pid,
        type=ptype,
        endpoint=endpoint,
        verified=True,
        identity_required=[],
        steps=[],
        notes="",
        source_url="https://example.org/privacy",
        verified_date="2027-01-01",
    )


class _ScriptedInput:
    """Returns scripted inputs in order, then raises EOFError."""

    def __init__(self, values):
        self._values = list(values)

    def __call__(self, prompt=""):
        if not self._values:
            raise EOFError
        return self._values.pop(0)


class TestMenu(unittest.TestCase):
    def setUp(self):
        self.tmpdir = tempfile.mkdtemp()
        self.fixtures_dir = Path(__file__).parent / "fixtures"
        self.services = load_registry("SE", self.fixtures_dir)
        self.profile = Profile(
            name="Anna Exempelsson",
            email="anna.exempelsson@example.com",
        )
        self.db = StateDB(Path(self.tmpdir) / "state.db")

    def tearDown(self):
        self.db.close()
        shutil.rmtree(self.tmpdir, ignore_errors=True)

    def _latest_state(self, service_id: str):
        rows = [
            r for r in self.db.history(self.profile.profile_id)
            if r["service_id"] == service_id
        ]
        return rows[-1]["state"] if rows else None

    def test_number_opens_official_url_and_shows_identity(self):
        opened = []
        output = []
        rc = run_menu(
            self.services,
            self.profile,
            self.db,
            input_fn=_ScriptedInput(["1", "q"]),
            print_fn=lambda *a, **k: output.append(" ".join(str(x) for x in a)),
            open_fn=opened.append,
        )
        self.assertEqual(rc, 0)
        self.assertEqual(opened, ["https://se-testbroker.example.org/remove"])
        joined = "\n".join(output)
        self.assertIn(self.profile.name, joined)
        self.assertIn(self.profile.email, joined)

    def test_done_tick_mappings(self):
        svc = self.services[0]
        pid = self.profile.profile_id

        # no row -> d creates manual_required then manual_done
        output = []
        rc = run_menu(
            [svc], self.profile, self.db,
            input_fn=_ScriptedInput(["d 1", "q"]),
            print_fn=lambda *a, **k: output.append(" ".join(str(x) for x in a)),
            open_fn=lambda url: None,
        )
        self.assertEqual(rc, 0)
        self.assertEqual(self._latest_state(svc.id), "manual_done")

        # seeded manual_required -> manual_done
        svc2 = _make_service(
            "se-manualreq",
            [_pathway("form", "manual_form", "https://se-manualreq.example.org/form")],
        )
        self.db.record_request(
            pid, svc2.id, "SE", "manual_form",
            "https://se-manualreq.example.org/form", state="manual_required",
        )
        run_menu(
            [svc2], self.profile, self.db,
            input_fn=_ScriptedInput(["d 1", "q"]),
            print_fn=lambda *a, **k: None,
            open_fn=lambda url: None,
        )
        self.assertEqual(self._latest_state(svc2.id), "manual_done")

        # seeded sent -> removal_confirmed
        svc3 = _make_service(
            "se-sent",
            [_pathway("email", "email", "privacy@se-sent.example.org")],
        )
        self.db.record_request(
            pid, svc3.id, "SE", "email",
            "privacy@se-sent.example.org", state="sent",
        )
        run_menu(
            [svc3], self.profile, self.db,
            input_fn=_ScriptedInput(["d 1", "q"]),
            print_fn=lambda *a, **k: None,
            open_fn=lambda url: None,
        )
        self.assertEqual(self._latest_state(svc3.id), "removal_confirmed")

        # seeded manual_done -> removal_confirmed
        svc4 = _make_service(
            "se-mandone",
            [_pathway("form", "manual_form", "https://se-mandone.example.org/form")],
        )
        self.db.record_request(
            pid, svc4.id, "SE", "manual_form",
            "https://se-mandone.example.org/form", state="manual_done",
        )
        run_menu(
            [svc4], self.profile, self.db,
            input_fn=_ScriptedInput(["d 1", "q"]),
            print_fn=lambda *a, **k: None,
            open_fn=lambda url: None,
        )
        self.assertEqual(self._latest_state(svc4.id), "removal_confirmed")

        # seeded removal_confirmed -> notice printed, state unchanged
        svc5 = _make_service(
            "se-confirmed",
            [_pathway("form", "manual_form", "https://se-confirmed.example.org/form")],
        )
        self.db.record_request(
            pid, svc5.id, "SE", "manual_form",
            "https://se-confirmed.example.org/form", state="removal_confirmed",
        )
        notice_output = []
        run_menu(
            [svc5], self.profile, self.db,
            input_fn=_ScriptedInput(["d 1", "q"]),
            print_fn=lambda *a, **k: notice_output.append(" ".join(str(x) for x in a)),
            open_fn=lambda url: None,
        )
        self.assertEqual(self._latest_state(svc5.id), "removal_confirmed")
        self.assertIn("removal_confirmed", "\n".join(notice_output))

    def test_done_uses_latest_of_multiple_rows(self):
        svc = _make_service(
            "se-multi",
            [_pathway("email", "email", "privacy@se-multi.example.org")],
        )
        pid = self.profile.profile_id
        self.db.record_request(
            pid, svc.id, "SE", "email",
            "privacy@se-multi.example.org", state="failed",
        )
        self.db.record_request(
            pid, svc.id, "SE", "email",
            "privacy@se-multi.example.org", state="manual_required",
        )
        rc = run_menu(
            [svc], self.profile, self.db,
            input_fn=_ScriptedInput(["d 1", "q"]),
            print_fn=lambda *a, **k: None,
            open_fn=lambda url: None,
        )
        self.assertEqual(rc, 0)
        self.assertEqual(self._latest_state(svc.id), "manual_done")

    def test_filter_cycle_all_todo_done(self):
        done_svc = _make_service(
            "se-done",
            [_pathway("form", "manual_form", "https://se-done.example.org/form")],
        )
        todo_svc = _make_service(
            "se-todo",
            [_pathway("form", "manual_form", "https://se-todo.example.org/form")],
        )
        self.db.record_request(
            self.profile.profile_id, done_svc.id, "SE", "manual_form",
            "https://se-done.example.org/form", state="removal_confirmed",
        )
        output = []
        rc = run_menu(
            [done_svc, todo_svc], self.profile, self.db,
            input_fn=_ScriptedInput(["f", "f", "f", "q"]),
            print_fn=lambda *a, **k: output.append(" ".join(str(x) for x in a)),
            open_fn=lambda url: None,
        )
        self.assertEqual(rc, 0)
        # Locate the rendered blocks after each f press: output[0] initial
        # (all), then one render per f cycling todo -> done -> all.
        renders = [line for line in output if "se-done" in line or "se-todo" in line]
        # Expect: all (2 lines) + todo (1) + done (1) + all (2)
        self.assertEqual(len(renders), 6)
        self.assertIn("se-done", renders[0])
        self.assertIn("se-todo", renders[1])
        self.assertIn("se-todo", renders[2])
        self.assertNotIn("se-done", renders[2])
        self.assertIn("se-done", renders[3])
        self.assertNotIn("se-todo", renders[3])
        self.assertIn("se-done", renders[4])
        self.assertIn("se-todo", renders[5])

    def test_bad_input_hints_and_eof_quits(self):
        output = []
        rc = run_menu(
            self.services, self.profile, self.db,
            input_fn=_ScriptedInput(["x", "d 99", "d", "", "q"]),
            print_fn=lambda *a, **k: output.append(" ".join(str(x) for x in a)),
            open_fn=lambda url: None,
        )
        self.assertEqual(rc, 0)
        joined = "\n".join(output).lower()
        self.assertIn("unknown", joined)
        self.assertIn("invalid service number", joined)
        self.assertIn("usage", joined)

        # EOFError -> rc 0
        def raise_eof(prompt=""):
            raise EOFError

        self.assertEqual(
            run_menu(
                self.services, self.profile, self.db,
                input_fn=raise_eof,
                print_fn=lambda *a, **k: None,
                open_fn=lambda url: None,
            ),
            0,
        )

        # KeyboardInterrupt -> rc 0
        def raise_ki(prompt=""):
            raise KeyboardInterrupt

        self.assertEqual(
            run_menu(
                self.services, self.profile, self.db,
                input_fn=raise_ki,
                print_fn=lambda *a, **k: None,
                open_fn=lambda url: None,
            ),
            0,
        )

    def test_removal_url_prefers_self_service_then_form(self):
        both = _make_service(
            "se-both",
            [
                _pathway("form", "manual_form", "https://se-both.example.org/form"),
                _pathway("self", "self_service", "https://se-both.example.org/self"),
            ],
        )
        self.assertEqual(_removal_url(both), "https://se-both.example.org/self")

        form_only = _make_service(
            "se-form",
            [_pathway("form", "manual_form", "https://se-form.example.org/form")],
        )
        self.assertEqual(_removal_url(form_only), "https://se-form.example.org/form")

        email_only = _make_service(
            "se-mail",
            [_pathway("email", "email", "privacy@se-mail.example.org")],
        )
        self.assertIsNone(_removal_url(email_only))

        opened = []
        output = []
        rc = run_menu(
            [email_only], self.profile, self.db,
            input_fn=_ScriptedInput(["1", "q"]),
            print_fn=lambda *a, **k: output.append(" ".join(str(x) for x in a)),
            open_fn=opened.append,
        )
        self.assertEqual(rc, 0)
        self.assertEqual(opened, [])
        self.assertIn("no removal url", "\n".join(output).lower())


if __name__ == "__main__":
    unittest.main()
