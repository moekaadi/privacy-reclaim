"""Tests for privacy_reclaim.profile and privacy_reclaim.mailutil (offline, fictitious data)."""

import hashlib
import json
import os
import tempfile
import unittest
from pathlib import Path

from privacy_reclaim import mailutil
from privacy_reclaim.profile import (
    Profile,
    ProfileError,
    load_profile,
    prompt_profile,
    save_profile,
)


def _scripted_input(answers):
    iterator = iter(answers)

    def _input(prompt=""):
        try:
            return next(iterator)
        except StopIteration:
            raise AssertionError("prompt_profile asked for more input than scripted") from None

    return _input


class TestMailUtil(unittest.TestCase):
    def test_sanitize_header_accepts_plain_text(self):
        self.assertEqual(mailutil.sanitize_header("Anna Exempelsson"), "Anna Exempelsson")
        self.assertEqual(mailutil.sanitize_header(""), "")

    def test_sanitize_header_rejects_control_chars(self):
        for bad in (
            "Anna\r\nBcc: victim@evil.example",
            "Anna\nBcc: victim@evil.example",
            "Anna\rBcc: victim@evil.example",
            "Anna\x00Exempelsson",
            "Anna\x01Exempelsson",
            "Anna\x7fExempelsson",
        ):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    mailutil.sanitize_header(bad)

    def test_sanitize_header_rejects_non_string(self):
        with self.assertRaises(ValueError):
            mailutil.sanitize_header(None)

    def test_validate_address_accepts_addr_spec(self):
        self.assertEqual(
            mailutil.validate_address("anna@example.org"), "anna@example.org"
        )
        self.assertEqual(
            mailutil.validate_address("anna.svensson+test@sub.example.org"),
            "anna.svensson+test@sub.example.org",
        )

    def test_validate_address_rejects_bad_input(self):
        for bad in (
            "",
            "not-an-email",
            "anna@example",
            "anna@example.org\r\nBcc: victim@evil.example",
            "Anna Exempelsson <anna@example.org>",
            "anna@example.org, b@example.org",
            "anna@example.org; b@example.org",
            " anna@example.org",
            "anna@example.org ",
            "anna@example.org\n",
            "@example.org",
            "anna@",
        ):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    mailutil.validate_address(bad)

    def test_validate_address_rejects_non_string(self):
        with self.assertRaises(ValueError):
            mailutil.validate_address(None)


class TestProfile(unittest.TestCase):
    def test_profile_id_stable_and_case_insensitive(self):
        p1 = Profile(name="Anna Exempelsson", email="anna@example.org")
        p2 = Profile(name="Anna Exempelsson", email="ANNA@EXAMPLE.ORG")
        expected = hashlib.sha256(b"anna@example.org").hexdigest()[:16]
        self.assertEqual(p1.profile_id, expected)
        self.assertEqual(p1.profile_id, p2.profile_id)
        self.assertEqual(len(p1.profile_id), 16)

    def test_roundtrip_save_load(self):
        with tempfile.TemporaryDirectory() as tmp:
            state_dir = Path(tmp) / "state"
            original = Profile(
                name="Anna Exempelsson",
                email="anna@example.org",
                city="Uppsala",
                postal_code="753 10",
                country="SE",
                birth_year=1980,
            )
            save_profile(original, state_dir)
            loaded = load_profile(state_dir)
            self.assertEqual(loaded, original)

    def test_roundtrip_optional_fields_none(self):
        with tempfile.TemporaryDirectory() as tmp:
            state_dir = Path(tmp) / "state"
            original = Profile(name="Anna Exempelsson", email="anna@example.org")
            save_profile(original, state_dir)
            loaded = load_profile(state_dir)
            self.assertEqual(loaded, original)
            self.assertIsNone(loaded.city)
            self.assertIsNone(loaded.postal_code)
            self.assertIsNone(loaded.country)
            self.assertIsNone(loaded.birth_year)

    def test_load_profile_missing_returns_none(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertIsNone(load_profile(Path(tmp) / "does-not-exist"))

    def test_save_profile_file_contains_only_known_keys(self):
        with tempfile.TemporaryDirectory() as tmp:
            state_dir = Path(tmp) / "state"
            save_profile(Profile(name="Anna Exempelsson", email="anna@example.org"), state_dir)
            raw = json.loads((state_dir / "profile.json").read_text(encoding="utf-8"))
            self.assertEqual(
                set(raw.keys()),
                {"name", "email", "city", "postal_code", "country", "birth_year"},
            )

    @unittest.skipIf(os.name == "nt", "POSIX permissions only")
    def test_save_profile_file_mode_0600(self):
        with tempfile.TemporaryDirectory() as tmp:
            state_dir = Path(tmp) / "state"
            save_profile(Profile(name="Anna Exempelsson", email="anna@example.org"), state_dir)
            mode = os.stat(state_dir / "profile.json").st_mode & 0o777
            self.assertEqual(mode, 0o600)

    def test_reject_control_chars_in_name(self):
        for bad_name in (
            "Anna\r\nBcc: victim@evil.example",
            "Anna\x00Exempelsson",
            "Anna\nExempelsson",
        ):
            with self.subTest(name=bad_name):
                with self.assertRaises(ProfileError):
                    Profile(name=bad_name, email="anna@example.org")

    def test_reject_empty_name(self):
        with self.assertRaises(ProfileError):
            Profile(name="   ", email="anna@example.org")

    def test_reject_invalid_email(self):
        for bad_email in (
            "not-an-email",
            "anna@example",
            "Anna Exempelsson <anna@example.org>",
            "anna@example.org\r\nBcc: victim@evil.example",
        ):
            with self.subTest(email=bad_email):
                with self.assertRaises(ProfileError):
                    Profile(name="Anna Exempelsson", email=bad_email)

    def test_reject_bad_birth_year(self):
        for bad_year in (1899, 2021, "1980", True):
            with self.subTest(year=bad_year):
                with self.assertRaises(ProfileError):
                    Profile(
                        name="Anna Exempelsson",
                        email="anna@example.org",
                        birth_year=bad_year,
                    )

    def test_accept_boundary_birth_years(self):
        self.assertEqual(
            Profile(name="Anna Exempelsson", email="anna@example.org", birth_year=1900).birth_year,
            1900,
        )
        self.assertEqual(
            Profile(name="Anna Exempelsson", email="anna@example.org", birth_year=2020).birth_year,
            2020,
        )

    def test_load_rejects_unknown_key(self):
        with tempfile.TemporaryDirectory() as tmp:
            state_dir = Path(tmp)
            (state_dir / "profile.json").write_text(
                json.dumps(
                    {
                        "name": "Anna Exempelsson",
                        "email": "anna@example.org",
                        "phone": "+46 000 000 000",
                    }
                ),
                encoding="utf-8",
            )
            with self.assertRaises(ProfileError) as ctx:
                load_profile(state_dir)
            self.assertIn("phone", str(ctx.exception))

    def test_load_rejects_forbidden_identity_keys(self):
        for key in (
            "personnummer",
            "cpr",
            "ssn",
            "social_security_number",
            "id_document",
        ):
            with self.subTest(key=key):
                with tempfile.TemporaryDirectory() as tmp:
                    state_dir = Path(tmp)
                    (state_dir / "profile.json").write_text(
                        json.dumps(
                            {
                                "name": "Anna Exempelsson",
                                "email": "anna@example.org",
                                key: "fictitious-value",
                            }
                        ),
                        encoding="utf-8",
                    )
                    with self.assertRaises(ProfileError) as ctx:
                        load_profile(state_dir)
                    self.assertIn(key, str(ctx.exception).lower())

    def test_load_rejects_forbidden_identity_key_case_insensitive(self):
        with tempfile.TemporaryDirectory() as tmp:
            state_dir = Path(tmp)
            (state_dir / "profile.json").write_text(
                json.dumps(
                    {
                        "name": "Anna Exempelsson",
                        "email": "anna@example.org",
                        "PersonNummer": "fictitious-value",
                    }
                ),
                encoding="utf-8",
            )
            with self.assertRaises(ProfileError):
                load_profile(state_dir)

    def test_load_rejects_missing_required_fields(self):
        with tempfile.TemporaryDirectory() as tmp:
            state_dir = Path(tmp)
            (state_dir / "profile.json").write_text(
                json.dumps({"name": "Anna Exempelsson"}), encoding="utf-8"
            )
            with self.assertRaises(ProfileError):
                load_profile(state_dir)

    def test_load_rejects_invalid_json(self):
        with tempfile.TemporaryDirectory() as tmp:
            state_dir = Path(tmp)
            (state_dir / "profile.json").write_text("{not json", encoding="utf-8")
            with self.assertRaises(ProfileError):
                load_profile(state_dir)

    def test_prompt_profile_collects_all_fields(self):
        answers = [
            "Anna Exempelsson",
            "anna@example.org",
            "Uppsala",
            "753 10",
            "SE",
            "1980",
        ]
        printed = []
        profile = prompt_profile(
            input_fn=_scripted_input(answers), print_fn=printed.append
        )
        self.assertEqual(
            profile,
            Profile(
                name="Anna Exempelsson",
                email="anna@example.org",
                city="Uppsala",
                postal_code="753 10",
                country="SE",
                birth_year=1980,
            ),
        )

    def test_prompt_profile_optional_fields_blank(self):
        answers = ["Anna Exempelsson", "anna@example.org", "", "", "", ""]
        profile = prompt_profile(
            input_fn=_scripted_input(answers), print_fn=lambda *a, **k: None
        )
        self.assertEqual(
            profile, Profile(name="Anna Exempelsson", email="anna@example.org")
        )

    def test_prompt_profile_rejects_then_reprompts(self):
        answers = [
            "",
            "Anna\r\nBcc: victim@evil.example",
            "Anna Exempelsson",
            "not-an-email",
            "anna@example.org",
            "Uppsala",
            "",
            "",
            "1899",
            "1980",
        ]
        printed = []
        profile = prompt_profile(
            input_fn=_scripted_input(answers), print_fn=printed.append
        )
        self.assertEqual(profile.name, "Anna Exempelsson")
        self.assertEqual(profile.email, "anna@example.org")
        self.assertEqual(profile.city, "Uppsala")
        self.assertEqual(profile.birth_year, 1980)
        self.assertTrue(printed, "expected validation messages to be printed")


if __name__ == "__main__":
    unittest.main()
