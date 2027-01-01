"""Tests for jurisdiction-aware sv/da/en request templates."""

from __future__ import annotations

import unittest
from dataclasses import replace

from privacy_reclaim.profile import Profile
from privacy_reclaim.registry import Pathway, Service
from privacy_reclaim.templates import TemplateError, choose_language, render_request

PROFILE = Profile(
    name="Anna Exempelsson",
    email="anna.exempelsson@example.org",
    city="Exempelstad",
    postal_code="12345",
    country="SE",
    birth_year=1990,
)

PROFILE_MINIMAL = Profile(
    name="Anna Exempelsson", email="anna.exempelsson@example.org"
)

PATHWAY = Pathway(
    id="email",
    type="email",
    endpoint="gdpr@se-testbroker.example.org",
    verified=True,
    identity_required=[],
    steps=[],
    notes="",
    source_url="https://se-testbroker.example.org/privacy",
    verified_date="2027-01-01",
)


def make_service(
    country: str = "SE",
    default_language: str = "sv",
    rights: list[str] | None = None,
    service_id: str = "se-testbroker",
) -> Service:
    return Service(
        id=service_id,
        canonical_id=service_id,
        display_name="Testbroker",
        country=country,
        website="https://testbroker.example.org",
        privacy_policy_url="https://testbroker.example.org/privacy",
        company_name="Testbroker AB",
        company_group="Example Group",
        aliases=[],
        pathways=[PATHWAY],
        rights=list(rights) if rights is not None else ["gdpr-art-17"],
        jurisdiction=country,
        default_language=default_language,
        limitations=["Fictitious service used only for tests."],
        sources=[
            {"url": "https://testbroker.example.org/privacy", "date": "2027-01-01"}
        ],
        last_verified="2027-01-01",
        status="active",
    )


class LanguageSelectionTests(unittest.TestCase):
    def test_choose_language_auto_and_override(self) -> None:
        svc = make_service(default_language="sv")
        self.assertEqual(choose_language(svc, "auto"), "sv")
        self.assertEqual(choose_language(svc, "da"), "da")
        self.assertEqual(choose_language(svc, "en"), "en")
        self.assertEqual(choose_language(svc, "sv"), "sv")

    def test_unknown_language_raises(self) -> None:
        svc = make_service()
        with self.assertRaises(TemplateError):
            choose_language(svc, "de")
        with self.assertRaises(TemplateError):
            render_request(svc, PATHWAY, PROFILE, "de")


class SwedenTemplateTests(unittest.TestCase):
    def test_sv_contains_conditional_gdpr_and_voluntary(self) -> None:
        svc = make_service("SE", "sv", ["gdpr-art-17"])
        subject, body = render_request(svc, PATHWAY, PROFILE, "sv")
        self.assertEqual(
            subject, "Begäran om borttagning av personuppgifter – Anna Exempelsson"
        )
        self.assertIn("i den mån GDPR är tillämplig på er behandling", body)
        self.assertIn("Artikel 17", body)
        self.assertIn("Artikel 12.3", body)
        self.assertIn("frivillig", body.lower())
        # No overclaiming: the template requests rather than demands.
        self.assertNotIn("omedelbart", body.lower())
        self.assertNotIn("stämmer er", body.lower())

    def test_mrkoll_variant_cites_imy(self) -> None:
        mrkoll = make_service(
            "SE",
            "sv",
            ["gdpr-art-17", "gdpr_art17_imy_2026"],
            service_id="se-mrkoll",
        )
        _, body = render_request(mrkoll, PATHWAY, PROFILE, "sv")
        self.assertIn("IMY", body)
        self.assertIn("3 november 2026", body)
        lower = body.lower()
        self.assertNotIn("stämmer", lower)
        self.assertNotIn("hot", lower)
        # The general template without the flag does not cite the decision.
        generic = make_service("SE", "sv", ["gdpr-art-17"])
        _, generic_body = render_request(generic, PATHWAY, PROFILE, "sv")
        self.assertNotIn("3 november 2026", generic_body)


class DenmarkTemplateTests(unittest.TestCase):
    def test_da_mentions_art17_and_deadline(self) -> None:
        svc = make_service("DK", "da", ["gdpr-art-17", "marketing"])
        subject, body = render_request(svc, PATHWAY, PROFILE, "da")
        self.assertEqual(
            subject, "Anmodning om sletning af personoplysninger – Anna Exempelsson"
        )
        self.assertIn("Artikel 17", body)
        self.assertIn("Artikel 12, stk. 3", body)
        self.assertIn("én måned", body)
        self.assertIn("Artikel 21, stk. 2", body)
        # Never offers to send ID by email.
        self.assertIn("officielle sikre", body.lower())


class UsTemplateTests(unittest.TestCase):
    def test_us_no_gdpr_mention(self) -> None:
        svc = make_service("US", "en", ["ccpa-deletion"])
        subject, body = render_request(svc, PATHWAY, PROFILE, "en")
        self.assertEqual(
            subject,
            "Request for removal of personal information – Anna Exempelsson",
        )
        self.assertNotIn("GDPR", body)
        self.assertNotIn("Article 17", body)
        self.assertIn("1798.105", body)
        self.assertIn("Cal. Civ. Code", body)
        self.assertIn("opt-out", body.lower())


class JurisdictionMatrixTests(unittest.TestCase):
    def test_us_in_sv_and_da_has_no_gdpr(self) -> None:
        svc = make_service("US", "en", ["ccpa-deletion"])
        for lang in ("sv", "da"):
            _, body = render_request(svc, PATHWAY, PROFILE, lang)
            self.assertNotIn("GDPR", body, msg=f"US service in {lang}")
            self.assertIn("1798.105", body, msg=f"US service in {lang}")

    def test_se_in_en_and_da_conditional_gdpr_voluntary_first(self) -> None:
        svc = make_service("SE", "sv", ["gdpr-art-17"])
        _, en_body = render_request(svc, PATHWAY, PROFILE, "en")
        self.assertIn("to the extent that the GDPR applies", en_body)
        self.assertIn("Article 17", en_body)
        self.assertIn("Article 12.3", en_body)
        self.assertIn("voluntary", en_body.lower())
        self.assertLess(
            en_body.lower().index("voluntary"),
            en_body.index("GDPR"),
        )

        _, da_body = render_request(svc, PATHWAY, PROFILE, "da")
        self.assertIn("i det omfang GDPR er anvendelig", da_body)
        self.assertIn("Artikel 17", da_body)
        self.assertIn("Artikel 12.3", da_body)
        self.assertIn("frivillig", da_body.lower())
        self.assertLess(
            da_body.lower().index("frivillig"),
            da_body.index("GDPR"),
        )

    def test_dk_in_en_art17_deadline_no_ccpa(self) -> None:
        svc = make_service("DK", "da", ["gdpr-art-17", "marketing"])
        subject, body = render_request(svc, PATHWAY, PROFILE, "en")
        self.assertEqual(
            subject,
            "Request for removal of personal information – Anna Exempelsson",
        )
        self.assertIn("Article 17", body)
        self.assertIn("Article 12.3", body)
        self.assertIn("Article 21(2)", body)
        self.assertIn("official secure", body.lower())
        self.assertNotIn("CCPA", body)
        self.assertNotIn("1798.105", body)

    def test_mrkoll_in_en_cites_imy_factually(self) -> None:
        mrkoll = make_service(
            "SE",
            "sv",
            ["gdpr-art-17", "gdpr_art17_imy_2026"],
            service_id="se-mrkoll",
        )
        _, body = render_request(mrkoll, PATHWAY, PROFILE, "en")
        self.assertIn("IMY", body)
        self.assertIn("3 November 2026", body)
        self.assertNotIn("lawsuit", body.lower())
        self.assertNotIn("legal action", body.lower())
        self.assertNotIn("threat", body.lower())


class SafetyAndShapeTests(unittest.TestCase):
    def test_no_sensitive_id_strings(self) -> None:
        templates = [
            (make_service("SE", "sv"), "sv"),
            (make_service("DK", "da"), "da"),
            (make_service("US", "en"), "en"),
            (
                make_service(
                    "SE", "sv", ["gdpr-art-17", "gdpr_art17_imy_2026"]
                ),
                "sv",
            ),
        ]
        for svc, lang in templates:
            subject, body = render_request(svc, PATHWAY, PROFILE, lang)
            combined = subject + "\n" + body
            for forbidden in ("personnummer", "CPR", "SSN"):
                self.assertNotIn(forbidden, combined)
            self.assertNotIn(str(PROFILE.email).upper() + ":", body)

    def test_subject_sanitized_rejects_crlf(self) -> None:
        p = Profile(name="Anna Exempelsson", email="anna@example.org")
        p.name = "Anna Exempelsson\r\nBcc: victim@evil.example"
        svc = make_service()
        with self.assertRaises(ValueError):
            render_request(svc, PATHWAY, p, "sv")

    def test_optional_fields_omitted_when_absent(self) -> None:
        for svc, lang in (
            (make_service("SE", "sv"), "sv"),
            (make_service("DK", "da"), "da"),
            (make_service("US", "en"), "en"),
        ):
            _, body = render_request(svc, PATHWAY, PROFILE_MINIMAL, lang)
            self.assertIn(PROFILE_MINIMAL.name, body)
            self.assertIn(PROFILE_MINIMAL.email, body)
            self.assertNotIn("Exempelstad", body)
            self.assertNotIn("12345", body)
            self.assertNotIn("1990", body)

    def test_body_is_bounded_and_plain(self) -> None:
        for svc, lang in (
            (make_service("SE", "sv"), "sv"),
            (make_service("DK", "da"), "da"),
            (make_service("US", "en"), "en"),
        ):
            _, body = render_request(svc, PATHWAY, PROFILE, lang)
            self.assertLessEqual(len(body.split()), 250)
            self.assertNotIn("<html", body.lower())


if __name__ == "__main__":
    unittest.main()
