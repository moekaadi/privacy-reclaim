"""Pure line renderers for the full-screen TUI."""

from __future__ import annotations

import re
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


_ACTIVE_TAB_STYLE = "\x1b[7m"
_RESET_STYLE = "\x1b[0m"
_TITLE_STYLE = "\x1b[1;36m"
_FOOTER_STYLE = "\x1b[1;33m"
_ANSI_RE = re.compile(r"\x1b\[[0-9;?]*[A-Za-z]")


def _fit(line: str, width: int) -> str:
    """Truncate/pad a line to exactly ``width`` visible characters."""
    if width <= 0:
        return ""
    out: list[str] = []
    visible = 0
    i = 0
    while i < len(line):
        if line[i] == "\x1b":
            match = _ANSI_RE.match(line, i)
            if match:
                out.append(match.group(0))
                i = match.end()
                continue
        if visible < width:
            out.append(line[i])
            visible += 1
        i += 1
    if visible < width:
        out.append(" " * (width - visible))
    return "".join(out)


def frame_screen(
    content: list[str],
    footer: str,
    width: int,
    height: int,
    header: str | None = None,
) -> list[str]:
    """Render a full-screen frame of exactly ``height`` lines, each ``width`` wide."""
    if height <= 0:
        return []
    width = max(1, width)
    title = header if header is not None else "privacy-reclaim"

    if width < 40 or height < 10:
        rows: list[str] = []
        if header and height >= 2:
            rows.append(header)
        capacity = max(0, height - len(rows) - 1)
        rows.extend(content[:capacity])
        while len(rows) < height - 1:
            rows.append("")
        rows.append(_FOOTER_STYLE + footer + _RESET_STYLE)
        rows = rows[:height]
        while len(rows) < height:
            rows.append("")
        return [_fit(row, width) for row in rows]

    inner = width - 4
    title_prefix = f"+-- {title} "
    if len(title_prefix) > width - 1:
        keep = max(0, width - 6)
        title_prefix = f"+-- {title[:keep]} "
    header_raw = title_prefix + "-" * max(0, width - len(title_prefix) - 1) + "+"
    header_row = _TITLE_STYLE + header_raw + _RESET_STYLE
    border = "+" + "-" * (width - 2) + "+"

    lines = [header_row]
    capacity = height - 3
    for idx in range(capacity):
        text = content[idx] if idx < len(content) else ""
        row = "| " + _fit(text, inner) + " |"
        lines.append(row)
    styled_footer = _FOOTER_STYLE + _fit(footer, inner) + _RESET_STYLE
    lines.append("| " + styled_footer + " |")
    lines.append(border)
    return [_fit(line, width) for line in lines[:height]]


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


SWEDEN_STATES = ("manual_required", "manual_done", "removal_confirmed")


def _sweden_state(service: Service, latest: dict[str, dict]) -> str:
    state = _state_of(service, latest)
    return state if state in SWEDEN_STATES else "not started"


def _sweden_method(service: Service) -> str:
    for pathway_type in ("self_service", "manual_form"):
        if any(pw.type == pathway_type for pw in service.pathways):
            return pathway_type
    return "manual"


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
        state = _sweden_state(svc, latest)
        done_marker = "✓" if state in DONE_STATES else "·"
        method = _sweden_method(svc)
        lines.append(
            f"{marker} {done_marker} {svc.display_name} — {method} ({state})"
        )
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
        done = "✓" if state in ("sent", "manual_done", "removal_confirmed") else "·"
        endpoint = next(
            (pw.endpoint for pw in svc.pathways if pw.type == "email" and pw.verified),
            "",
        )
        lines.append(
            f"{marker} {box} {done} {svc.display_name} — {state} ({endpoint})"
        )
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
