"""Tests for guided manual removal workflows."""

from __future__ import annotations

import unittest

from privacy_reclaim.manual import render_guide, supported
from privacy_reclaim.registry import Pathway, Service


def make_pathway(
    pathway_id: str = "opt-out-form",
    pathway_type: str = "manual_form",
    endpoint: str = "https://us-testbroker.example.org/opt-out",
    verified: bool = True,
    identity_required: list[str] | None = None,
    steps: list[str] | None = None,
    notes: str = "Fictitious opt-out form.",
) -> Pathway:
    return Pathway(
        id=pathway_id,
        type=pathway_type,
        endpoint=endpoint,
        verified=verified,
        identity_required=list(identity_required)
        if identity_required is not None
        else ["email"],
        steps=list(steps)
        if steps is not None
        else ["Open the opt-out form", "Enter your details", "Submit the request"],
        notes=notes,
        source_url="https://us-testbroker.example.org/privacy",
        verified_date="2027-01-01",
    )


def make_service(pathways: list[Pathway] | None = None) -> Service:
    return Service(
        id="us-testbroker",
        canonical_id="us-testbroker",
        display_name="Testbroker United States",
        country="US",
        website="https://us-testbroker.example.org",
        privacy_policy_url="https://us-testbroker.example.org/privacy",
        company_name="Testbroker Inc.",
        company_group="Example Group",
        aliases=["Testbroker US"],
        pathways=pathways if pathways is not None else [make_pathway()],
        rights=["ccpa-deletion"],
        jurisdiction="US",
        default_language="en",
        limitations=["Removal is not guaranteed for public-record data."],
        sources=[
            {"url": "https://us-testbroker.example.org/privacy", "date": "2027-01-01"}
        ],
        last_verified="2027-01-01",
        status="active",
    )


class SupportedTests(unittest.TestCase):
    def test_verified_email_is_unsupported(self) -> None:
        pathway = make_pathway(
            pathway_id="email",
            pathway_type="email",
            endpoint="gdpr@us-testbroker.example.org",
            verified=True,
        )
        self.assertFalse(supported(pathway))

    def test_manual_types_and_unverified_email_supported(self) -> None:
        self.assertTrue(supported(make_pathway(pathway_type="manual_form")))
        self.assertTrue(supported(make_pathway(pathway_type="self_service")))
        self.assertTrue(
            supported(
                make_pathway(
                    pathway_id="email-unverified",
                    pathway_type="email",
                    endpoint="privacy-unverified@us-testbroker.example.org",
                    verified=False,
                )
            )
        )


class GuideTests(unittest.TestCase):
    def test_guide_contains_endpoint_and_all_steps(self) -> None:
        pathway = make_pathway(
            steps=[
                "Open the opt-out form",
                "Enter your name and email",
                "Submit the request and note the reference",
            ]
        )
        service = make_service([pathway])
        guide = render_guide(service, pathway, "en")
        self.assertIn(pathway.endpoint, guide)
        for idx, step in enumerate(pathway.steps, start=1):
            self.assertIn(step, guide)
            self.assertIn(f"{idx}.", guide)
        self.assertIn(service.privacy_policy_url, guide)
        self.assertIn("Removal is not guaranteed", guide)

    def test_bankid_mitid_warning_present(self) -> None:
        pathway = make_pathway(
            pathway_id="self-service",
            pathway_type="self_service",
            endpoint="https://us-testbroker.example.org/remove",
            identity_required=["bankid", "mitid"],
            steps=["Log in with BankID", "Confirm removal"],
        )
        guide = render_guide(make_service([pathway]), pathway, "sv")
        self.assertIn("BankID", guide)
        self.assertIn("MitID", guide)
        self.assertIn("complete this yourself on the official site", guide)

    def test_completion_command_present(self) -> None:
        pathway = make_pathway()
        for lang in ("sv", "da", "en"):
            guide = render_guide(make_service([pathway]), pathway, lang)
            command = "python privacy_reclaim.py --complete-manual us-testbroker"
            self.assertIn(command, guide)
            self.assertTrue(guide.rstrip().endswith(command))

    def test_unverified_email_renders_as_manual_only(self) -> None:
        pathway = make_pathway(
            pathway_id="email-unverified",
            pathway_type="email",
            endpoint="privacy-unverified@dk-testbroker-b.example.org",
            verified=False,
            identity_required=[],
            steps=[],
            notes="Unverified endpoint; never used for sending.",
        )
        service = make_service([pathway])
        guide = render_guide(service, pathway, "en")
        self.assertIn(pathway.endpoint, guide)
        self.assertIn("unverified", guide.lower())
        self.assertIn("manual-only", guide.lower())
        self.assertIn("do not send", guide.lower())

    def test_never_requests_id_documents(self) -> None:
        pathway = make_pathway(identity_required=["bankid"])
        guide = render_guide(make_service([pathway]), pathway, "en")
        self.assertIn("do not send id documents", guide.lower())
        self.assertNotIn("personnummer", guide.lower())
        self.assertNotIn("cpr", guide.lower())
        self.assertNotIn("ssn", guide.lower())


if __name__ == "__main__":
    unittest.main()
