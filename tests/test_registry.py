"""Tests for privacy_reclaim.registry (fixtures only, fully offline)."""

import copy
import json
import tempfile
import unittest
from pathlib import Path

from privacy_reclaim import registry

FIXTURES = Path(__file__).resolve().parent / "fixtures"


def _load_raw(country: str) -> dict:
    return json.loads(
        (FIXTURES / f"registry_{country.lower()}.json").read_text(encoding="utf-8")
    )


class TestLoadRegistry(unittest.TestCase):
    def test_load_fixture_se(self):
        services = registry.load_registry("SE", FIXTURES)
        self.assertEqual(len(services), 1)
        svc = services[0]
        self.assertIsInstance(svc, registry.Service)
        self.assertEqual(svc.id, "se-testbroker")
        self.assertEqual(svc.canonical_id, "se-testbroker")
        self.assertEqual(svc.display_name, "Testbroker Sweden")
        self.assertEqual(svc.country, "SE")
        self.assertEqual(svc.website, "https://se-testbroker.example.org")
        self.assertEqual(svc.privacy_policy_url, "https://se-testbroker.example.org/privacy")
        self.assertEqual(svc.company_name, "Testbroker AB")
        self.assertEqual(svc.company_group, "Example Group")
        self.assertEqual(svc.aliases, ["Testbroker SE"])
        self.assertEqual(svc.rights, ["gdpr-art-17"])
        self.assertEqual(svc.jurisdiction, "SE")
        self.assertEqual(svc.default_language, "sv")
        self.assertEqual(svc.limitations, ["Fictitious service used only for tests."])
        self.assertEqual(svc.sources, [{"url": "https://se-testbroker.example.org/privacy", "date": "2027-01-01"}])
        self.assertEqual(svc.last_verified, "2027-01-01")
        self.assertEqual(svc.status, "active")
        self.assertEqual(len(svc.pathways), 2)
        email = svc.pathways[0]
        self.assertIsInstance(email, registry.Pathway)
        self.assertEqual(email.id, "email")
        self.assertEqual(email.type, "email")
        self.assertEqual(email.endpoint, "gdpr@se-testbroker.example.org")
        self.assertIs(email.verified, True)
        self.assertEqual(email.identity_required, [])
        self.assertEqual(email.steps, [])
        self.assertEqual(email.source_url, "https://se-testbroker.example.org/privacy")
        self.assertEqual(email.verified_date, "2027-01-01")
        self.assertEqual(svc.pathways[1].type, "self_service")

    def test_eu_empty(self):
        self.assertEqual(registry.load_registry("EU", FIXTURES), [])

    def test_unverified_email_allowed_but_flagged(self):
        services = registry.load_registry("DK", FIXTURES)
        unverified = [
            p
            for s in services
            for p in s.pathways
            if p.type == "email" and p.verified is False
        ]
        self.assertEqual(len(unverified), 1)
        self.assertIs(unverified[0].verified, False)
        self.assertEqual(unverified[0].id, "email-unverified")

    def test_inactive_service_loads(self):
        services = registry.load_registry("DK", FIXTURES)
        inactive = [s for s in services if s.status == "inactive"]
        self.assertEqual([s.id for s in inactive], ["dk-testbroker-inactive"])

    def test_load_registry_rejects_unknown_top_level_key(self):
        raw = _load_raw("SE")
        raw["typo_key"] = True
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / "se.json").write_text(json.dumps(raw), encoding="utf-8")
            with self.assertRaises(registry.RegistryError):
                registry.load_registry("SE", Path(tmp))

    def test_load_registry_rejects_country_mismatch(self):
        raw = _load_raw("SE")
        raw["services"][0]["country"] = "DK"
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / "se.json").write_text(json.dumps(raw), encoding="utf-8")
            with self.assertRaises(registry.RegistryError):
                registry.load_registry("SE", Path(tmp))

    def test_load_registry_rejects_invalid_json(self):
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / "se.json").write_text("{not json", encoding="utf-8")
            with self.assertRaises(registry.RegistryError):
                registry.load_registry("SE", Path(tmp))

    def test_load_registry_rejects_unsupported_country(self):
        with self.assertRaises(registry.RegistryError):
            registry.load_registry("DE", FIXTURES)

    def test_load_registry_prefers_cc_json_over_registry_cc_json(self):
        raw_plain = _load_raw("SE")
        raw_plain["services"][0]["display_name"] = "Plain Filename Wins"
        raw_prefixed = _load_raw("SE")
        raw_prefixed["services"][0]["display_name"] = "Prefixed Filename Loses"
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            (tmp_path / "se.json").write_text(json.dumps(raw_plain), encoding="utf-8")
            (tmp_path / "registry_se.json").write_text(
                json.dumps(raw_prefixed), encoding="utf-8"
            )
            services = registry.load_registry("SE", tmp_path)
            self.assertEqual([s.display_name for s in services], ["Plain Filename Wins"])


class TestValidateService(unittest.TestCase):
    def setUp(self):
        self.service = copy.deepcopy(_load_raw("SE")["services"][0])

    def test_valid_service_has_no_errors(self):
        self.assertEqual(registry.validate_service(self.service), [])

    def test_validate_rejects_missing_fields(self):
        del self.service["display_name"]
        del self.service["pathways"]
        errors = registry.validate_service(self.service)
        self.assertTrue(any("display_name" in e for e in errors), errors)
        self.assertTrue(any("pathways" in e for e in errors), errors)

    def test_validate_rejects_missing_pathway_fields(self):
        del self.service["pathways"][0]["endpoint"]
        errors = registry.validate_service(self.service)
        self.assertTrue(any("endpoint" in e for e in errors), errors)

    def test_validate_rejects_http_url(self):
        self.service["website"] = "http://se-testbroker.example.org"
        self.service["pathways"][1]["endpoint"] = "http://se-testbroker.example.org/remove"
        errors = registry.validate_service(self.service)
        self.assertTrue(any("website" in e for e in errors), errors)
        self.assertTrue(any("endpoint" in e for e in errors), errors)

    def test_validate_rejects_bad_country(self):
        self.service["country"] = "DE"
        errors = registry.validate_service(self.service)
        self.assertTrue(any("country" in e for e in errors), errors)

    def test_validate_rejects_unknown_key(self):
        self.service["typo_field"] = "x"
        errors = registry.validate_service(self.service)
        self.assertTrue(any("typo_field" in e for e in errors), errors)

    def test_validate_rejects_unknown_pathway_key(self):
        self.service["pathways"][0]["typo_field"] = "x"
        errors = registry.validate_service(self.service)
        self.assertTrue(any("typo_field" in e for e in errors), errors)

    def test_validate_rejects_bad_email_endpoint(self):
        for bad in ("not-an-email", "a@b", "a\r\nb@example.org", "a@example.org, b@example.org"):
            with self.subTest(bad=bad):
                service = copy.deepcopy(_load_raw("SE")["services"][0])
                service["pathways"][0]["endpoint"] = bad
                errors = registry.validate_service(service)
                self.assertTrue(any("endpoint" in e for e in errors), errors)

    def test_validate_rejects_bad_id_and_language_and_status_and_date(self):
        self.service["id"] = "SE_Testbroker"
        self.service["default_language"] = "de"
        self.service["status"] = "deleted"
        self.service["last_verified"] = "2027-13-40"
        errors = registry.validate_service(self.service)
        self.assertTrue(any(e.startswith("id") or "id" in e for e in errors), errors)
        self.assertTrue(any("default_language" in e for e in errors), errors)
        self.assertTrue(any("status" in e for e in errors), errors)
        self.assertTrue(any("last_verified" in e for e in errors), errors)

    def test_validate_rejects_non_bool_verified(self):
        self.service["pathways"][0]["verified"] = "yes"
        errors = registry.validate_service(self.service)
        self.assertTrue(any("verified" in e for e in errors), errors)

    def test_validate_rejects_bad_pathway_type(self):
        self.service["pathways"][0]["type"] = "carrier_pigeon"
        errors = registry.validate_service(self.service)
        self.assertTrue(any("type" in e for e in errors), errors)


class TestResolveAndDedup(unittest.TestCase):
    def test_resolve_dedups_and_orders(self):
        services = registry.resolve_services(["SE", "DK", "US", "EU"], FIXTURES)
        ids = [s.id for s in services]
        self.assertEqual(
            ids,
            ["se-testbroker", "dk-testbroker-a", "dk-testbroker-b", "dk-testbroker-c", "dk-testbroker-inactive", "us-testbroker"],
        )
        # duplicates in the country list do not duplicate services
        again = registry.resolve_services(["SE", "SE", "DK", "US", "EU"], FIXTURES)
        self.assertEqual([s.id for s in again], ids)
        # dedup by id keeps first occurrence and preserves order
        self.assertEqual(len(ids), len(set(ids)))

    def test_shared_endpoint_same_dedup_key(self):
        dk = registry.load_registry("DK", FIXTURES)
        a = next(s for s in dk if s.id == "dk-testbroker-a")
        b = next(s for s in dk if s.id == "dk-testbroker-b")
        email_a = next(p for p in a.pathways if p.id == "email")
        email_b = next(p for p in b.pathways if p.id == "email")
        self.assertEqual(registry.dedup_key(email_a), registry.dedup_key(email_b))

    def test_dedup_key_normalizes_whitespace_and_case(self):
        p = registry.Pathway(
            id="email",
            type="email",
            endpoint="  Privacy@Example.ORG ",
            verified=True,
            identity_required=[],
            steps=[],
            notes="",
            source_url="https://example.org/privacy",
            verified_date="2027-01-01",
        )
        self.assertEqual(registry.dedup_key(p), "privacy@example.org")


if __name__ == "__main__":
    unittest.main()
