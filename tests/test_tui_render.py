"""Tests for pure TUI screen renderers."""
import dataclasses
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from privacy_reclaim.profile import Profile
from privacy_reclaim.registry import Pathway, load_registry
from privacy_reclaim.tui_render import (
    email_lines,
    guide_lines,
    home_lines,
    profile_lines,
    sweden_lines,
    tab_bar,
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
        steps=[],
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


class TestTabBar(unittest.TestCase):
    def test_brackets_only_active_tab(self):
        bar = tab_bar("Home")
        self.assertIn("[Home]", bar)
        self.assertNotIn("[Sweden]", bar)
        self.assertIn("Sweden", bar)
        self.assertIn("Email", bar)
        self.assertIn("Profile", bar)

        self.assertIn("[Email]", tab_bar("Email"))
        self.assertNotIn("[Home]", tab_bar("Email"))

    def test_active_tab_is_colored(self):
        bar = tab_bar("Home")
        self.assertIn("\x1b[1;36m[Home]\x1b[0m", bar)
        self.assertIn("\x1b[1;36m[Email]\x1b[0m", tab_bar("Email"))
        # Inactive tabs are not wrapped in the color sequence.
        self.assertNotIn("\x1b[1;36mSweden", bar)


class TestHomeLines(unittest.TestCase):
    def test_required_phrases_and_progress(self):
        services = [
            make_service("se-a", "A"),
            make_service("se-b", "B"),
            make_service("se-c", "C"),
        ]
        latest = {
            "se-a": {"state": "manual_done"},
            "se-b": {"state": "sent"},
        }
        text = "\n".join(home_lines(Profile(name="Moe", email="moe@example.org"), services, latest))
        self.assertIn("Moe", text)
        self.assertIn("not legal advice", text.lower())
        self.assertIn("no account", text.lower())
        self.assertIn("telemetry", text.lower())
        self.assertIn("Progress: 1 of 3 done", text)
        self.assertIn("data broker", text.lower())


class TestSwedenLines(unittest.TestCase):
    def test_selected_marker_and_done_checkbox(self):
        services = [
            make_service("se-hitta", "Hitta"),
            make_service("se-eniro", "Eniro"),
        ]
        latest = {"se-hitta": {"state": "manual_done"}}
        lines = sweden_lines(services, latest, selected=1)
        hitta = next(line for line in lines if "Hitta" in line)
        eniro = next(line for line in lines if "Eniro" in line)
        self.assertIn("[x]", hitta)
        self.assertNotIn(">", hitta)
        self.assertIn(">", eniro)
        self.assertIn("[ ]", eniro)

    def test_empty_list_has_message(self):
        lines = sweden_lines([], {}, selected=0)
        self.assertTrue(any("no" in line.lower() for line in lines))


class TestEmailLines(unittest.TestCase):
    def test_checked_marker_and_status(self):
        services = [
            make_service("se-ratsit", "Ratsit", ptype="email"),
            make_service("se-merinfo", "Merinfo", ptype="email"),
        ]
        latest = {"se-ratsit": {"state": "sent"}}
        lines = email_lines(services, latest, selected=0, checked={"se-ratsit"})
        ratsit = next(line for line in lines if "Ratsit" in line)
        merinfo = next(line for line in lines if "Merinfo" in line)
        self.assertIn("[x]", ratsit)
        self.assertIn(">", ratsit)
        self.assertIn("sent", ratsit)
        self.assertIn("[ ]", merinfo)
        self.assertNotIn(">", merinfo)


class TestGuideLines(unittest.TestCase):
    def test_contains_guide_identity_and_url(self):
        svc = make_service("se-hitta", "Hitta")
        pw = svc.pathways[0]
        p = Profile(name="Moe Test", email="moe@example.org")
        text = "\n".join(guide_lines(svc, pw, "GUIDE BODY", p))
        self.assertIn("GUIDE BODY", text)
        self.assertIn("Moe Test", text)
        self.assertIn("moe@example.org", text)
        self.assertIn(pw.endpoint, text)


class TestProfileLines(unittest.TestCase):
    def test_fields_and_selection(self):
        p = Profile(
            name="Moe Test",
            email="moe@example.org",
            city="Umea",
            postal_code="90300",
            country="SE",
            birth_year=1990,
        )
        lines = profile_lines(p, selected=1)
        text = "\n".join(lines)
        for label in ("name", "email", "city", "postal_code", "country", "birth_year"):
            self.assertIn(label, text)
        for value in ("Moe Test", "moe@example.org", "Umea", "90300", "SE", "1990"):
            self.assertIn(value, text)
        email_line = next(line for line in lines if "email" in line)
        name_line = next(line for line in lines if "name" in line)
        self.assertIn(">", email_line)
        self.assertNotIn(">", name_line)


if __name__ == "__main__":
    unittest.main()
