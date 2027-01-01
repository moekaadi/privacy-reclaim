"""Tests for the real broker registries populated from Phase 1 research."""

from __future__ import annotations

import json
import unittest
from pathlib import Path
from urllib.parse import urlparse

from privacy_reclaim.registry import dedup_key, load_registry

REPO_ROOT = Path(__file__).resolve().parent.parent
REGISTRY_DIR = REPO_ROOT / "registries"


def _load_raw(country: str) -> dict:
    return json.loads((REGISTRY_DIR / f"{country.lower()}.json").read_text(encoding="utf-8"))


class RealRegistryTests(unittest.TestCase):
    def test_all_registries_validate(self) -> None:
        for country in ("SE", "DK", "US", "EU"):
            with self.subTest(country=country):
                services = load_registry(country, REGISTRY_DIR)
                self.assertIsInstance(services, list)

    def test_mvp_counts(self) -> None:
        self.assertEqual(len(load_registry("SE", REGISTRY_DIR)), 15)
        self.assertEqual(len(load_registry("DK", REGISTRY_DIR)), 5)
        self.assertEqual(len(load_registry("US", REGISTRY_DIR)), 5)
        self.assertEqual(len(load_registry("EU", REGISTRY_DIR)), 0)

    def test_mvp_service_ids(self) -> None:
        expected = {
            "SE": {
                "se-hitta", "se-eniro", "se-ratsit", "se-mrkoll", "se-merinfo",
                "se-mantal", "se-upplysning", "se-birthday", "se-lexbase",
                "se-krimfup", "se-fuplex", "se-verifiera", "se-biluppgifter",
                "se-fordonssok", "se-truecaller",
            },
            "DK": {
                "dk-krak",
                "dk-degulesider",
                "dk-paqle",
                "dk-proff",
                "dk-findvirk",
            },
            "US": {
                "us-whitepages",
                "us-spokeo",
                "us-beenverified",
                "us-peoplefinders",
                "us-intelius",
            },
        }
        for country, ids in expected.items():
            with self.subTest(country=country):
                got = {s.id for s in load_registry(country, REGISTRY_DIR)}
                self.assertEqual(got, ids)

    def test_required_metadata(self) -> None:
        expected_language = {"SE": "sv", "DK": "da", "US": "en"}
        for country in ("SE", "DK", "US"):
            for service in load_registry(country, REGISTRY_DIR):
                with self.subTest(service=service.id):
                    # >= 1 source URL with ISO verification date
                    self.assertGreaterEqual(len(service.sources), 1)
                    for source in service.sources:
                        self.assertTrue(source["url"].startswith("https://"))
                        self.assertRegex(source["date"], r"^\d{4}-\d{2}-\d{2}$")
                    self.assertRegex(service.last_verified, r"^\d{4}-\d{2}-\d{2}$")
                    self.assertTrue(
                        service.privacy_policy_url.startswith("https://")
                    )
                    self.assertTrue(
                        len(service.limitations) > 0
                        and all(lim.strip() for lim in service.limitations)
                    )
                    self.assertGreaterEqual(len(service.pathways), 1)
                    self.assertEqual(service.country, country)
                    self.assertEqual(service.jurisdiction, country)
                    self.assertEqual(
                        service.default_language, expected_language[country]
                    )
                    if service.id == "se-upplysning":
                        self.assertEqual(service.status, "inactive")
                    else:
                        self.assertEqual(service.status, "active")
                    self.assertEqual(service.canonical_id, service.canonical_id.lower())
                    for pathway in service.pathways:
                        self.assertTrue(pathway.source_url.startswith("https://"))
                        self.assertRegex(
                            pathway.verified_date, r"^\d{4}-\d{2}-\d{2}$"
                        )
                        self.assertIsInstance(pathway.identity_required, list)
                        if pathway.type in ("manual_form", "self_service"):
                            self.assertTrue(pathway.endpoint.startswith("https://"))
                            self.assertTrue(
                                len(pathway.steps) > 0,
                                f"{service.id}/{pathway.id} needs steps",
                            )

    def test_no_unverified_email_sent_path(self) -> None:
        for country in ("SE", "DK", "US"):
            for service in load_registry(country, REGISTRY_DIR):
                for pathway in service.pathways:
                    if pathway.type == "email" and not pathway.verified:
                        with self.subTest(
                            service=service.id, pathway=pathway.id
                        ):
                            self.assertTrue(
                                pathway.notes.strip(),
                                "unverified email pathway must carry an explanatory note",
                            )

    def test_shared_endpoints_present(self) -> None:
        dk = {s.id: s for s in load_registry("DK", REGISTRY_DIR)}
        krak_email = [
            p for p in dk["dk-krak"].pathways if p.type == "email"
        ]
        dgs_email = [
            p for p in dk["dk-degulesider"].pathways if p.type == "email"
        ]
        self.assertEqual(len(krak_email), 1)
        self.assertEqual(len(dgs_email), 1)
        self.assertEqual(
            dedup_key(krak_email[0]), dedup_key(dgs_email[0])
        )
        self.assertEqual(
            dedup_key(krak_email[0]), "privacy@krak.dk"
        )
        self.assertEqual(
            dk["dk-degulesider"].canonical_id, dk["dk-krak"].canonical_id
        )
        self.assertNotEqual(
            dk["dk-krak"].pathways[0].endpoint,
            dk["dk-degulesider"].pathways[0].endpoint,
        )

        us = {s.id: s for s in load_registry("US", REGISTRY_DIR)}
        intelius = us["us-intelius"]
        hosts = {
            urlparse(p.endpoint).hostname
            for p in intelius.pathways
            if p.type in ("manual_form", "self_service")
        }
        self.assertIn("suppression.peopleconnect.us", hosts)

    def test_peoplefinders_no_email_pathway(self) -> None:
        us = {s.id: s for s in load_registry("US", REGISTRY_DIR)}
        pathways = us["us-peoplefinders"].pathways
        self.assertTrue(pathways)
        self.assertFalse(any(p.type == "email" for p in pathways))
        self.assertTrue(
            any(
                "email" in lim.lower()
                for lim in us["us-peoplefinders"].limitations
            ),
            "PeopleFinders email refusal must be recorded in limitations",
        )

    def test_fictitious_free(self) -> None:
        free_mail_domains = {
            "gmail.com",
            "yahoo.com",
            "hotmail.com",
            "outlook.com",
            "example.com",
            "example.org",
        }
        for country in ("SE", "DK", "US", "EU"):
            raw_text = (REGISTRY_DIR / f"{country.lower()}.json").read_text(
                encoding="utf-8"
            ).lower()
            with self.subTest(country=country):
                self.assertNotIn("example.com", raw_text)
                self.assertNotIn("example.org", raw_text)
        for service in (
            load_registry("SE", REGISTRY_DIR)
            + load_registry("DK", REGISTRY_DIR)
            + load_registry("US", REGISTRY_DIR)
        ):
            for pathway in service.pathways:
                if pathway.type == "email":
                    domain = pathway.endpoint.rsplit("@", 1)[-1].lower()
                    with self.subTest(service=service.id, domain=domain):
                        self.assertNotIn(domain, free_mail_domains)
                        self.assertTrue(
                            domain.endswith((".se", ".dk", ".com", ".us", ".net")),
                            f"unexpected email domain {domain}",
                        )

    def test_brief_specifics(self) -> None:
        se = {s.id: s for s in load_registry("SE", REGISTRY_DIR)}
        self.assertIn("gdpr_art17_imy_2026", se["se-mrkoll"].rights)
        self.assertTrue(
            any("2027-04-27" in lim for lim in se["se-ratsit"].limitations),
            "Ratsit permit expiry 2027-04-27 must be recorded in limitations",
        )
        # Verified email endpoints per D6
        self.assertTrue(
            any(
                p.type == "email"
                and p.endpoint == "gdpr@ratsit.se"
                and p.verified
                for p in se["se-ratsit"].pathways
            )
        )
        self.assertTrue(
            any(
                p.type == "email"
                and p.endpoint == "info@merinfo.se"
                and p.verified
                for p in se["se-merinfo"].pathways
            )
        )

        dk = {s.id: s for s in load_registry("DK", REGISTRY_DIR)}
        self.assertNotIn("dk-118", dk)
        self.assertIn("dk-findvirk", dk)
        # Paqle email was not confirmed on the live page in re-verification.
        paqle_emails = [
            p for p in dk["dk-paqle"].pathways if p.type == "email"
        ]
        self.assertEqual(len(paqle_emails), 1)
        self.assertFalse(paqle_emails[0].verified)
        self.assertTrue(paqle_emails[0].notes.strip())

        us = {s.id: s for s in load_registry("US", REGISTRY_DIR)}
        self.assertEqual(
            set(us["us-intelius"].aliases),
            {"truthfinder", "instantcheckmate", "ussearch"},
        )
        self.assertEqual(us["us-intelius"].canonical_id, "us-intelius")
        for service_id, email in (
            ("us-whitepages", "privacyrequest@whitepages.com"),
            ("us-spokeo", "privacy@spokeo.com"),
            ("us-beenverified", "privacy@beenverified.com"),
        ):
            with self.subTest(service=service_id):
                self.assertTrue(
                    any(
                        p.type == "email"
                        and p.endpoint == email
                        and p.verified
                        for p in us[service_id].pathways
                    )
                )

        eu = _load_raw("EU")
        self.assertEqual(eu, {"country": "EU", "services": []})


if __name__ == "__main__":
    unittest.main()
