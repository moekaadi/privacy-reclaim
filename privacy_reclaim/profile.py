"""Minimal local profile with a strict PII schema."""

from __future__ import annotations

import hashlib
import json
import os
from dataclasses import dataclass
from pathlib import Path
from typing import Callable

from .mailutil import sanitize_header, validate_address

PROFILE_FILENAME = "profile.json"

PROFILE_FIELDS = ("name", "email", "city", "postal_code", "country", "birth_year")
REQUIRED_FIELDS = ("name", "email")

# Identity numbers/documents are never collected.
FORBIDDEN_KEYS = (
    "personnummer",
    "cpr",
    "ssn",
    "social_security_number",
    "id_document",
)


class ProfileError(ValueError):
    """Raised when profile data is invalid, unsafe or malformed."""


def _has_control_chars(value: str) -> bool:
    return any(ord(ch) < 0x20 or ord(ch) == 0x7F for ch in value)


@dataclass
class Profile:
    name: str
    email: str
    city: str | None = None
    postal_code: str | None = None
    country: str | None = None
    birth_year: int | None = None

    def __post_init__(self) -> None:
        self.validate()

    def validate(self) -> None:
        if not isinstance(self.name, str) or not self.name.strip():
            raise ProfileError("name must be a non-empty string")
        try:
            sanitize_header(self.name)
        except ValueError as exc:
            raise ProfileError(f"name is invalid: {exc}") from exc

        if not isinstance(self.email, str):
            raise ProfileError("email must be a string")
        try:
            validate_address(self.email)
        except ValueError as exc:
            raise ProfileError(f"email is invalid: {exc}") from exc

        for field_name in ("city", "postal_code", "country"):
            value = getattr(self, field_name)
            if value is None:
                continue
            if not isinstance(value, str):
                raise ProfileError(f"{field_name} must be a string or null")
            if _has_control_chars(value):
                raise ProfileError(f"{field_name} contains control characters")

        if self.birth_year is not None:
            if (
                isinstance(self.birth_year, bool)
                or not isinstance(self.birth_year, int)
                or not 1900 <= self.birth_year <= 2020
            ):
                raise ProfileError("birth_year must be an integer between 1900 and 2020")

    @property
    def profile_id(self) -> str:
        return hashlib.sha256(self.email.strip().lower().encode()).hexdigest()[:16]

    def to_dict(self) -> dict:
        return {
            "name": self.name,
            "email": self.email,
            "city": self.city,
            "postal_code": self.postal_code,
            "country": self.country,
            "birth_year": self.birth_year,
        }


def load_profile(state_dir: Path) -> Profile | None:
    """Load ``<state_dir>/profile.json``; return None when it does not exist."""
    path = Path(state_dir) / PROFILE_FILENAME
    if not path.exists():
        return None
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except OSError as exc:
        raise ProfileError(f"cannot read profile file: {exc}") from exc
    except json.JSONDecodeError as exc:
        raise ProfileError(f"profile file is not valid JSON: {exc}") from exc

    if not isinstance(raw, dict):
        raise ProfileError("profile file must contain a JSON object")

    lowered = {key.lower() for key in raw if isinstance(key, str)}
    forbidden = sorted(k for k in FORBIDDEN_KEYS if k in lowered)
    if forbidden:
        raise ProfileError(
            "profile contains forbidden identity field(s): "
            + ", ".join(forbidden)
            + " (personnummer/CPR/SSN/ID documents are never stored)"
        )

    unknown = sorted(key for key in raw if key not in PROFILE_FIELDS)
    if unknown:
        raise ProfileError(
            "profile contains unknown field(s): " + ", ".join(unknown)
        )

    missing = [key for key in REQUIRED_FIELDS if key not in raw]
    if missing:
        raise ProfileError(
            "profile is missing required field(s): " + ", ".join(missing)
        )

    return Profile(
        name=raw["name"],
        email=raw["email"],
        city=raw.get("city"),
        postal_code=raw.get("postal_code"),
        country=raw.get("country"),
        birth_year=raw.get("birth_year"),
    )


def save_profile(p: Profile, state_dir: Path) -> None:
    """Write ``<state_dir>/profile.json`` with restrictive permissions (0600)."""
    state_dir = Path(state_dir)
    state_dir.mkdir(parents=True, exist_ok=True)
    try:
        os.chmod(state_dir, 0o700)
    except OSError:
        pass

    path = state_dir / PROFILE_FILENAME
    payload = json.dumps(p.to_dict(), indent=2, ensure_ascii=False) + "\n"
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8") as handle:
        handle.write(payload)
    try:
        os.chmod(path, 0o600)
    except OSError:
        pass


def _ask_required(
    prompt: str,
    input_fn: Callable[[str], str],
    print_fn: Callable[[str], None],
    validator: Callable[[str], None],
    label: str,
) -> str:
    while True:
        value = input_fn(prompt)
        if not isinstance(value, str):
            value = str(value)
        value = value.strip()
        try:
            validator(value)
        except ProfileError as exc:
            print_fn(f"Invalid {label}: {exc}")
            continue
        return value


def _ask_optional_text(
    prompt: str,
    input_fn: Callable[[str], str],
    print_fn: Callable[[str], None],
    label: str,
) -> str | None:
    while True:
        value = input_fn(prompt)
        if not isinstance(value, str):
            value = str(value)
        value = value.strip()
        if not value:
            return None
        if _has_control_chars(value):
            print_fn(f"Invalid {label}: control characters are not allowed")
            continue
        return value


def prompt_profile(
    input_fn: Callable[[str], str] = input,
    print_fn: Callable[[str], None] = print,
) -> Profile:
    """Interactively collect and validate the minimal profile."""
    name = _ask_required(
        "Full name (required): ",
        input_fn,
        print_fn,
        lambda v: Profile(name=v, email="placeholder@example.org"),
        "name",
    )
    email = _ask_required(
        "Email address (required): ",
        input_fn,
        print_fn,
        lambda v: Profile(name="placeholder", email=v),
        "email address",
    )
    city = _ask_optional_text(
        "City (optional, press Enter to skip): ", input_fn, print_fn, "city"
    )
    postal_code = _ask_optional_text(
        "Postal code (optional, press Enter to skip): ", input_fn, print_fn, "postal code"
    )
    country = _ask_optional_text(
        "Country (optional, press Enter to skip): ", input_fn, print_fn, "country"
    )

    birth_year: int | None = None
    while True:
        raw = input_fn("Birth year 1900-2020 (optional, press Enter to skip): ")
        if not isinstance(raw, str):
            raw = str(raw)
        raw = raw.strip()
        if not raw:
            break
        try:
            parsed = int(raw)
        except ValueError:
            print_fn("Invalid birth year: enter a number between 1900 and 2020")
            continue
        if not 1900 <= parsed <= 2020:
            print_fn("Invalid birth year: enter a number between 1900 and 2020")
            continue
        birth_year = parsed
        break

    return Profile(
        name=name,
        email=email,
        city=city,
        postal_code=postal_code,
        country=country,
        birth_year=birth_year,
    )
