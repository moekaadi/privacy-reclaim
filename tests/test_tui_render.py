"""Tests for pure TUI screen renderers."""
import dataclasses
import re
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from privacy_reclaim.profile import Profile
from privacy_reclaim.registry import Pathway, load_registry
from privacy_reclaim.tui_render import (
    SECTION_EMAIL,
    SECTION_SELF,
    TABS,
    country_lines,
    email_lines,
    frame_screen,
    guide_lines,
    home_lines,
    profile_lines,
    sweden_lines,
    tab_bar,
    tab_rows,
)

FIXTURES = Path(__file__).parent / "fixtures"

ANSI_RE = re.compile(r"\x1b\[[0-9;?]*[A-Za-z]")


def visible_len(line):
    return len(ANSI_RE.sub("", line))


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
    def test_tab_order_and_no_email_tab(self):
        self.assertEqual(
            TABS, ("Home", "Profile", "Sweden", "Denmark", "International")
        )
        self.assertNotIn("Email", TABS)
        bar = tab_bar("Home")
        order = ["Home", "Profile", "Sweden", "Denmark", "International"]
        positions = [bar.index(name) for name in order]
        self.assertEqual(positions, sorted(positions))

    def test_brackets_only_active_tab(self):
        bar = tab_bar("Home")
        self.assertIn("[Home]", bar)
        self.assertNotIn("[Sweden]", bar)
        for name in ("Profile", "Sweden", "Denmark", "International"):
            self.assertIn(name, bar)

        self.assertIn("[Denmark]", tab_bar("Denmark"))
        self.assertNotIn("[Home]", tab_bar("Denmark"))

    def test_active_tab_is_colored(self):
        bar = tab_bar("Home")
        self.assertIn("\x1b[7m[Home]\x1b[0m", bar)
        self.assertIn("\x1b[7m[International]\x1b[0m", tab_bar("International"))
        # Inactive tabs are not wrapped in the style sequence.
        self.assertNotIn("\x1b[7mSweden", bar)


class TestFrameScreen(unittest.TestCase):
    def test_80x24_returns_24_lines_with_content_footer_and_header(self):
        lines = frame_screen(
            ["hello content", "second line"],
            "footer text",
            width=80,
            height=24,
            header="My Title",
        )
        self.assertEqual(len(lines), 24)
        joined = "\n".join(lines)
        self.assertIn("My Title", joined)
        self.assertIn("hello content", joined)
        self.assertIn("second line", joined)
        self.assertIn("footer text", joined)
        for line in lines:
            self.assertEqual(visible_len(line), 80)

    def test_truncates_long_lines_to_width(self):
        lines = frame_screen(["x" * 200], "foot", width=50, height=12)
        self.assertEqual(len(lines), 12)
        for line in lines:
            self.assertEqual(visible_len(line), 50)
        self.assertNotIn("x" * 60, "\n".join(lines))

    def test_pads_short_content_and_fills_height(self):
        lines = frame_screen(["short"], "f", width=60, height=10)
        self.assertEqual(len(lines), 10)
        self.assertTrue(all(visible_len(line) == 60 for line in lines))

    def test_ansi_codes_do_not_count_toward_width(self):
        colored = "\x1b[7m[Home]\x1b[0m"
        lines = frame_screen([colored], "foot", width=40, height=10)
        for line in lines:
            self.assertEqual(visible_len(line), 40)
        self.assertIn(colored, "\n".join(lines))

    def test_footer_is_styled_in_normal_and_tiny_paths(self):
        normal = frame_screen(["content"], "footer text", width=60, height=10)
        normal_footer = next(line for line in normal if "footer text" in line)
        self.assertIn("\x1b[1;33m", normal_footer)
        self.assertIn("\x1b[0m", normal_footer)
        self.assertIn("footer text", ANSI_RE.sub("", normal_footer))

        tiny = frame_screen(["content"], "footer text", width=20, height=5)
        tiny_footer = next(line for line in tiny if "footer" in line)
        self.assertIn("\x1b[1;33m", tiny_footer)
        self.assertIn("\x1b[0m", tiny_footer)
        for line in normal + tiny:
            self.assertLessEqual(visible_len(line), 60)
        for line in normal:
            self.assertEqual(visible_len(line), 60)
        for line in tiny:
            self.assertLessEqual(visible_len(line), 20)

    def test_tiny_terminal_fallback_still_returns_height_lines(self):
        for width, height in ((20, 5), (39, 10), (40, 9), (5, 1)):
            lines = frame_screen(["content"], "footer", width=width, height=height)
            self.assertEqual(len(lines), height)
            for line in lines:
                self.assertLessEqual(visible_len(line), width)
        self.assertEqual(frame_screen([], "f", width=10, height=0), [])


class TestHomeLines(unittest.TestCase):
    def test_required_phrases_and_no_progress(self):
        text = "\n".join(home_lines(Profile(name="Moe", email="moe@example.org")))
        self.assertIn("Moe", text)
        self.assertIn("not legal advice", text.lower())
        self.assertIn("no account", text.lower())
        self.assertIn("telemetry", text.lower())
        self.assertNotIn("Progress", text)
        self.assertIn("data broker", text.lower())
        for tab in ("Home", "Profile", "Sweden", "Denmark", "International"):
            self.assertIn(tab, text)


def _make_service_with_pathways(sid, name, country, pathways):
    base = make_service(sid, name)
    return dataclasses.replace(
        base,
        country=country,
        jurisdiction=country,
        pathways=pathways,
    )


def _pw(ptype, verified=True, endpoint=None):
    return Pathway(
        id=f"{ptype}-{verified}",
        type=ptype,
        endpoint=endpoint or (
            "https://example.org/remove"
            if ptype != "email"
            else "gdpr@example.org"
        ),
        verified=verified,
        identity_required=[],
        steps=[],
        notes="",
        source_url="https://example.org/privacy",
        verified_date="2027-01-01",
    )


class TestTabRows(unittest.TestCase):
    def test_sweden_self_service_first_and_no_duplicates(self):
        form = _make_service_with_pathways(
            "se-form", "Form", "SE", [_pw("manual_form")]
        )
        email = _make_service_with_pathways(
            "se-mail", "Mail", "SE", [_pw("email")]
        )
        # Duplicate of se-form by website hostname (case-insensitive).
        dup = dataclasses.replace(
            form, id="se-form-copy", website="HTTPS://SE-FORM.EXAMPLE.ORG"
        )
        rows = tab_rows([email, form, dup], "Sweden")
        self.assertEqual(
            rows, [(SECTION_SELF, form), (SECTION_EMAIL, email)]
        )

    def test_denmark_classification_paqle_hidden(self):
        krak = _make_service_with_pathways(
            "dk-krak",
            "Krak",
            "DK",
            [_pw("self_service"), _pw("email", verified=False)],
        )
        paqle = _make_service_with_pathways(
            "dk-paqle", "Paqle", "DK", [_pw("email", verified=False)]
        )
        proff = _make_service_with_pathways(
            "dk-proff", "Proff", "DK", [_pw("email")]
        )
        rows = tab_rows([paqle, proff, krak], "Denmark")
        self.assertEqual(
            rows, [(SECTION_SELF, krak), (SECTION_EMAIL, proff)]
        )
        names = [svc.display_name for _, svc in rows]
        self.assertNotIn("Paqle", names)

    def test_international_email_first_and_excludes_se_dk_duplicates(self):
        us_mail = _make_service_with_pathways(
            "us-mail", "US Mail", "US", [_pw("email")]
        )
        us_form = _make_service_with_pathways(
            "us-form", "US Form", "US", [_pw("manual_form")]
        )
        # Same id as a SE service.
        dup_id = _make_service_with_pathways(
            "se-form", "Dup ID", "US", [_pw("email")]
        )
        # Same hostname as a DK service.
        dup_host = _make_service_with_pathways(
            "xx-host", "Dup Host", "US", [_pw("email")]
        )
        dup_host = dataclasses.replace(
            dup_host, website="https://WWW.KRAK.DK"
        )
        se_form = _make_service_with_pathways(
            "se-form", "SE Form", "SE", [_pw("manual_form")]
        )
        dk_krak = _make_service_with_pathways(
            "dk-krak", "Krak", "DK", [_pw("self_service")]
        )
        dk_krak = dataclasses.replace(
            dk_krak, website="https://www.krak.dk"
        )
        unverified = _make_service_with_pathways(
            "us-unver", "Unver", "US", [_pw("email", verified=False)]
        )
        rows = tab_rows(
            [us_form, us_mail, dup_id, dup_host, unverified, se_form, dk_krak],
            "International",
        )
        self.assertEqual(
            rows, [(SECTION_EMAIL, us_mail), (SECTION_SELF, us_form)]
        )


class TestCountryLines(unittest.TestCase):
    def test_headings_and_markers(self):
        form = _make_service_with_pathways(
            "se-form", "Form", "SE", [_pw("manual_form")]
        )
        mail = _make_service_with_pathways(
            "se-mail", "Mail", "SE", [_pw("email")]
        )
        rows = [(SECTION_SELF, form), (SECTION_EMAIL, mail)]
        lines = country_lines(
            rows, {"se-form": {"state": "manual_done"}}, selected=1,
            checked={"se-mail"},
        )
        text = "\n".join(lines)
        self.assertIn("Self-service / forms", text)
        self.assertIn("Email", text)
        form_line = next(line for line in lines if "Form" in line)
        mail_line = next(line for line in lines if "Mail" in line)
        self.assertIn("✓", form_line)
        self.assertIn("manual_form", form_line)
        self.assertNotIn(">", form_line)
        self.assertIn(">", mail_line)
        self.assertIn("[x]", mail_line)
        self.assertIn("(", mail_line)


class TestSwedenLines(unittest.TestCase):
    def test_selected_marker_and_done_marker(self):
        services = [
            make_service("se-hitta", "Hitta"),
            make_service("se-eniro", "Eniro"),
        ]
        latest = {"se-hitta": {"state": "manual_done"}}
        lines = sweden_lines(services, latest, selected=1)
        hitta = next(line for line in lines if "Hitta" in line)
        eniro = next(line for line in lines if "Eniro" in line)
        self.assertIn("✓", hitta)
        self.assertIn("·", eniro)
        self.assertNotIn("[x]", hitta)
        self.assertNotIn("[ ]", eniro)
        self.assertNotIn(">", hitta)
        self.assertIn(">", eniro)
        self.assertIn("(manual_done)", hitta)
        self.assertIn("(not started)", eniro)

    def test_method_prefers_manual_pathway_over_email(self):
        ratsit = make_service("se-ratsit", "Ratsit", ptype="email")
        forms = make_service("se-eniro", "Eniro", ptype="manual_form")
        self_service = make_service("se-hitta", "Hitta", ptype="self_service")
        plain = make_service("se-plain", "Plain", ptype="self_service")
        plain = dataclasses.replace(
            plain,
            pathways=[
                Pathway(
                    id="weird",
                    type="email",
                    endpoint="gdpr@se-plain.example.org",
                    verified=False,
                    identity_required=[],
                    steps=[],
                    notes="",
                    source_url="https://example.org/privacy",
                    verified_date="2027-01-01",
                )
            ],
        )
        self_email = make_service("se-both", "Both", ptype="email")
        both_pw = Pathway(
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
        self_email = dataclasses.replace(
            self_email, pathways=[self_email.pathways[0], both_pw]
        )
        services = [ratsit, forms, self_service, self_email, plain]
        lines = sweden_lines(services, {}, selected=0)
        ratsit_line = next(line for line in lines if "Ratsit" in line)
        eniro_line = next(line for line in lines if "Eniro" in line)
        hitta_line = next(line for line in lines if "Hitta" in line)
        both_line = next(line for line in lines if "Both" in line)
        plain_line = next(line for line in lines if "Plain" in line)
        self.assertIn("— manual (", ratsit_line)
        self.assertIn("(not started)", ratsit_line)
        self.assertNotIn("email", ratsit_line)
        self.assertIn("— manual_form (", eniro_line)
        self.assertIn("— self_service (", hitta_line)
        self.assertIn("— self_service (", both_line)
        self.assertIn("— manual (", plain_line)

    def test_stale_email_states_are_shown_as_not_started(self):
        services = [make_service("se-ratsit", "Ratsit", ptype="email")]
        for stale in ("sent", "failed", "opened", "pending", "sending"):
            lines = sweden_lines(services, {"se-ratsit": {"state": stale}}, 0)
            line = lines[0]
            self.assertIn("(not started)", line)
            self.assertNotIn("✓", line)
            self.assertIn("·", line)
        for valid in ("manual_required", "manual_done", "removal_confirmed"):
            lines = sweden_lines(services, {"se-ratsit": {"state": valid}}, 0)
            self.assertIn(f"({valid})", lines[0])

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
        self.assertIn("✓", ratsit)
        self.assertIn("[ ]", merinfo)
        self.assertNotIn(">", merinfo)
        self.assertNotIn("✓", merinfo)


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
