"""Pure line renderers for the full-screen TUI."""

from __future__ import annotations

from typing import Iterable

from .profile import Profile
from .registry import Pathway, Service

DONE_STATES = ("manual_done", "removal_confirmed")

TABS = ("Home", "Sweden", "Email", "Profile")
PROFILE_FIELD_LABELS = (
    ("name", "name"),
    ("email", "email"),
    ("city", "city"),
    ("postal_code", "postal_code"),
    ("country", "country"),
    ("birth_year", "birth_year"),
)


_ACTIVE_TAB_STYLE = "\x1b[1;36m"
_RESET_STYLE = "\x1b[0m"


def tab_bar(active: str) -> str:
    """Render the tab bar with the active tab bracketed and highlighted."""
    parts = []
    for name in TABS:
        if name == active:
            parts.append(f"{_ACTIVE_TAB_STYLE}[{name}]{_RESET_STYLE}")
        else:
            parts.append(name)
    return "  ".join(parts)


def _state_of(service: Service, latest: dict[str, dict]) -> str:
    return latest.get(service.id, {}).get("state", "not started")


def _is_done(service: Service, latest: dict[str, dict]) -> bool:
    return _state_of(service, latest) in DONE_STATES


def home_lines(
    profile: Profile,
    services: list[Service],
    latest: dict[str, dict],
) -> list[str]:
    """Static intro and progress from the state DB."""
    total = len(services)
    done = sum(1 for svc in services if _is_done(svc, latest))
    return [
        "privacy-reclaim",
        "",
        "Local-only tool to request removal of your personal data from data brokers.",
        "Created by Moe. This is not legal advice.",
        "Local only: no account, no telemetry, no cloud service.",
        "",
        f"Progress: {done} of {total} done",
        "",
        "Tabs: Home, Sweden (manual guides), Email (checked email requests), Profile.",
        "Arrow keys/Tab switch tabs, Enter activates, q quits.",
    ]


def sweden_lines(
    services: list[Service],
    latest: dict[str, dict],
    selected: int,
) -> list[str]:
    """List manual Swedish services with selection and done markers."""
    if not services:
        return ["No manual Swedish services to show."]
    lines: list[str] = []
    for idx, svc in enumerate(services):
        marker = ">" if idx == selected else " "
        box = "[x]" if _is_done(svc, latest) else "[ ]"
        state = _state_of(svc, latest)
        method = svc.pathways[0].type if svc.pathways else "manual"
        lines.append(f"{marker} {box} {svc.display_name} — {method} ({state})")
    return lines


def guide_lines(
    service: Service,
    pathway: Pathway,
    guide_text: str,
    profile: Profile,
) -> list[str]:
    """Guide screen: rendered manual guide plus identity line for copy-paste."""
    lines = [line for line in guide_text.splitlines()]
    lines.extend(
        [
            "",
            f"Identity: {profile.name} <{profile.email}>",
            f"Open website: {pathway.endpoint}",
            "Enter = open official URL · m = mark done · Esc = back",
        ]
    )
    return lines


def email_lines(
    services: list[Service],
    latest: dict[str, dict],
    selected: int,
    checked: Iterable[str],
) -> list[str]:
    """Email services with checkbox, selection marker and current status."""
    checked_set = set(checked)
    if not services:
        return ["No verified-email services to show."]
    lines: list[str] = []
    for idx, svc in enumerate(services):
        marker = ">" if idx == selected else " "
        box = "[x]" if svc.id in checked_set else "[ ]"
        state = _state_of(svc, latest)
        endpoint = next(
            (pw.endpoint for pw in svc.pathways if pw.type == "email" and pw.verified),
            "",
        )
        lines.append(f"{marker} {box} {svc.display_name} — {state} ({endpoint})")
    return lines


def profile_lines(profile: Profile, selected: int) -> list[str]:
    """Profile field list with selected marker."""
    lines: list[str] = []
    for idx, (field_name, label) in enumerate(PROFILE_FIELD_LABELS):
        marker = ">" if idx == selected else " "
        value = getattr(profile, field_name)
        shown = "" if value is None else str(value)
        lines.append(f"{marker} {label}: {shown}")
    return lines
