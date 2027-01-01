"""Full-screen tabbed TUI over the existing registry, profile and state DB."""

from __future__ import annotations

import getpass
import json
import sys
import time
import webbrowser
from pathlib import Path
from typing import Callable

from .mailer import SmtpConfig
from .manual import render_guide
from .profile import Profile, ProfileError, save_profile
from .registry import Service
from .state import StateDB
from .templates import choose_language
from .tui_keys import read_key as default_read_key
from .tui_render import (
    PROFILE_FIELD_LABELS,
    email_lines,
    guide_lines,
    home_lines,
    profile_lines,
    sweden_lines,
    tab_bar,
)
from .workflow import execute_email, plan_requests, preview

ENTER_ALT_SCREEN = "\x1b[?1049h\x1b[?25l"
LEAVE_ALT_SCREEN = "\x1b[?25h\x1b[?1049l"
CLEAR_SCREEN = "\x1b[2J\x1b[H"

DONE_STATES = ("manual_done", "removal_confirmed")


def has_verified_email(service: Service) -> bool:
    """True when the service has a verified email pathway."""
    return any(
        pw.type == "email" and pw.verified for pw in service.pathways
    )


def manual_pathway(service: Service):
    """Return the first self_service pathway, else the first manual_form."""
    for pathway_type in ("self_service", "manual_form"):
        for pathway in service.pathways:
            if pathway.type == pathway_type:
                return pathway
    return None


def _latest_states(db: StateDB, profile_id: str) -> dict[str, dict]:
    latest: dict[str, dict] = {}
    for row in db.history(profile_id):
        latest[row["service_id"]] = row
    return latest


def mark_done(
    service: Service,
    p: Profile,
    db: StateDB,
    latest: dict[str, dict],
    write: Callable[[str], object],
) -> None:
    """Advance a service toward done based on its latest state, without StateError."""
    row = latest.get(service.id)
    if row is None:
        pathway = manual_pathway(service)
        request_type = pathway.type if pathway is not None else "manual_form"
        endpoint = pathway.endpoint if pathway is not None else service.website
        db.record_request(
            p.profile_id,
            service.id,
            service.country,
            request_type,
            endpoint,
            state="manual_required",
        )
        db.complete_manual(p.profile_id, service.id)
        write(f"{service.id}: marked manual_done\n")
        return

    state = row["state"]
    if state == "manual_required":
        db.complete_manual(p.profile_id, service.id)
        write(f"{service.id}: marked manual_done\n")
    elif state in ("sent", "manual_done"):
        db.confirm_removal(p.profile_id, service.id)
        write(f"{service.id}: marked removal_confirmed\n")
    elif state == "removal_confirmed":
        write(f"{service.id}: already removal_confirmed\n")
    else:
        write(f"{service.id}: latest state is {state}; no done action\n")


def _edit_profile_field(
    profile: Profile,
    selected: int,
    state_dir: Path,
    input_fn: Callable[[str], str],
) -> tuple[Profile, str]:
    field_name, label = PROFILE_FIELD_LABELS[selected]
    current = getattr(profile, field_name)
    prompt = f"{label} [{'' if current is None else current}]: "
    try:
        typed = input_fn(prompt)
    except (EOFError, KeyboardInterrupt):
        return profile, "Edit cancelled"
    if typed is None:
        typed = ""
    if not isinstance(typed, str):
        typed = str(typed)
    if typed == "":
        return profile, f"{label} unchanged"

    data = profile.to_dict()
    optional = field_name in ("city", "postal_code", "country", "birth_year")
    if typed == "-":
        if not optional:
            return profile, f"Invalid {label}: required field cannot be empty"
        data[field_name] = None
    elif field_name == "birth_year":
        try:
            data[field_name] = int(typed)
        except ValueError:
            return profile, "Invalid birth_year: enter a number between 1900 and 2020"
    else:
        data[field_name] = typed

    try:
        new_profile = Profile(**data)
    except ProfileError as exc:
        return profile, f"Invalid profile: {exc}"
    save_profile(new_profile, state_dir)
    return new_profile, f"{label} updated"


def _manual_services(services: list[Service]) -> list[Service]:
    return [svc for svc in services if not has_verified_email(svc)]


def _email_services(services: list[Service]) -> list[Service]:
    return [svc for svc in services if has_verified_email(svc)]


def _load_settings(state_dir: Path) -> dict:
    settings_path = Path(state_dir) / "settings.json"
    if not settings_path.exists():
        return {}
    try:
        data = json.loads(settings_path.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except Exception:
        return {}


def _send_selected(
    checked_services: list[Service],
    p: Profile,
    db: StateDB,
    state_dir: Path,
    write: Callable[[str], object],
    input_fn: Callable[[str], str],
    getpass_fn: Callable[[str], str],
    sleep_fn: Callable[[float], object],
) -> str:
    """Preview checked services, require exact SEND, then execute email sends."""
    if not checked_services:
        return "No services selected (Space toggles)"

    planned = plan_requests(checked_services, p, db, 5)
    email_plans = [
        plan for plan in planned
        if plan.kind == "email" and plan.skip_reason is None
    ]
    skipped = [plan for plan in planned if plan.skip_reason is not None]
    skip_summary = ", ".join(
        f"{plan.service.id} ({plan.skip_reason})" for plan in skipped
    )
    if not email_plans:
        if skip_summary:
            return f"No email requests to send: {skip_summary}"
        return "No email requests to send"

    write(preview(planned, p, "auto"))
    if skip_summary:
        write(f"Skipped: {skip_summary}\n")

    try:
        typed = input_fn("Type SEND to authorize: ")
    except (EOFError, KeyboardInterrupt):
        return "Send cancelled"
    if typed != "SEND":
        return "Send not authorized; nothing sent"

    settings = _load_settings(state_dir)
    try:
        host = settings.get("host") or input_fn("SMTP host: ").strip()
        raw_port = settings.get("port")
        if raw_port in (None, ""):
            raw_port = input_fn("SMTP port (587): ") or "587"
        try:
            port = int(raw_port)
        except (TypeError, ValueError):
            return "error: invalid SMTP port"
        username = settings.get("username") or input_fn("SMTP username: ").strip()
        password = getpass_fn("SMTP password: ")
    except (EOFError, KeyboardInterrupt):
        return "Send cancelled"

    config = SmtpConfig(host, port, username)
    result = execute_email(
        email_plans, p, db, config, password, "auto", sleep_fn=sleep_fn
    )
    summary = (
        f"{result.get('sent', 0)} sent, "
        f"{result.get('delivery_uncertain', 0)} uncertain, "
        f"{result.get('failed', 0)} failed"
    )
    if skip_summary:
        return f"Skipped: {skip_summary}; {summary}"
    return summary


def run_tui(
    services: list[Service],
    p: Profile,
    db: StateDB,
    state_dir: Path,
    input_fn: Callable[[str], str] = input,
    getpass_fn: Callable[[str], str] = getpass.getpass,
    open_fn: Callable[[str], object] = webbrowser.open,
    read_key: Callable[[], str] = default_read_key,
    write: Callable[[str], object] = sys.stdout.write,
    sleep_fn: Callable[[float], object] = time.sleep,
) -> int:
    """Run the interactive TUI. Always returns 0 on quit/EOF/interrupt."""
    tabs = ["Home", "Sweden", "Email", "Profile"]
    active = "Home"
    selections = {"Sweden": 0, "Email": 0, "Profile": 0}
    checked_emails: set[str] = set()
    guide = None
    message = ""
    profile = p

    try:
        write(ENTER_ALT_SCREEN)
        while True:
            latest = _latest_states(db, profile.profile_id)
            sweden = _manual_services(services)
            emails = _email_services(services)

            if active == "Sweden" and sweden:
                selections["Sweden"] %= len(sweden)
            else:
                selections["Sweden"] = 0
            if active == "Email" and emails:
                selections["Email"] %= len(emails)
            else:
                selections["Email"] = 0
            selections["Profile"] %= len(PROFILE_FIELD_LABELS)

            lines = [tab_bar(active), ""]
            if guide is not None:
                guide_service, guide_pathway = guide
                lang = choose_language(guide_service, "auto")
                guide_text = render_guide(guide_service, guide_pathway, lang)
                lines.extend(
                    guide_lines(guide_service, guide_pathway, guide_text, profile)
                )
                if message:
                    lines.extend(["", message])
                lines.extend(
                    ["", "Enter open website · m mark done · Esc back · q quit"]
                )
            else:
                if active == "Home":
                    lines.extend(home_lines(profile, services, latest))
                    footer = "Left/Right/Tab switch tab · q quit"
                elif active == "Sweden":
                    lines.extend(sweden_lines(sweden, latest, selections["Sweden"]))
                    footer = (
                        "Up/Down select · Enter open guide · "
                        "Left/Right/Tab switch tab · q quit"
                    )
                elif active == "Email":
                    lines.extend(
                        email_lines(
                            emails,
                            latest,
                            selections["Email"],
                            checked_emails,
                        )
                    )
                    footer = (
                        "Up/Down select · Space toggle · s preview & send · "
                        "Left/Right/Tab switch tab · q quit"
                    )
                else:  # Profile
                    lines.extend(profile_lines(profile, selections["Profile"]))
                    footer = (
                        "Up/Down select · Enter edit field · "
                        "Left/Right/Tab switch tab · q quit"
                    )
                if message:
                    lines.extend(["", message])
                lines.extend(["", footer])

            write(CLEAR_SCREEN + "\n".join(lines) + "\n")

            key = read_key()
            if key in ("q", "EOF"):
                break

            if guide is not None:
                guide_service, guide_pathway = guide
                if key == "ESC":
                    guide = None
                    message = ""
                elif key == "ENTER":
                    open_fn(guide_pathway.endpoint)
                    message = f"Opened {guide_pathway.endpoint}"
                elif key == "m":
                    latest = _latest_states(db, profile.profile_id)
                    parts: list[str] = []
                    mark_done(
                        guide_service, profile, db, latest, parts.append
                    )
                    message = "".join(parts).strip()
                continue

            if key in ("RIGHT", "TAB"):
                idx = tabs.index(active)
                active = tabs[(idx + 1) % len(tabs)]
                message = ""
                continue
            if key == "LEFT":
                idx = tabs.index(active)
                active = tabs[(idx - 1) % len(tabs)]
                message = ""
                continue

            if key in ("UP", "DOWN"):
                delta = 1 if key == "DOWN" else -1
                if active == "Sweden" and sweden:
                    selections["Sweden"] = (selections["Sweden"] + delta) % len(sweden)
                elif active == "Email" and emails:
                    selections["Email"] = (selections["Email"] + delta) % len(emails)
                elif active == "Profile":
                    selections["Profile"] = (
                        selections["Profile"] + delta
                    ) % len(PROFILE_FIELD_LABELS)
                continue

            if key == "SPACE" and active == "Email" and emails:
                svc = emails[selections["Email"]]
                if svc.id in checked_emails:
                    checked_emails.remove(svc.id)
                else:
                    checked_emails.add(svc.id)
                continue

            if key == "s" and active == "Email":
                checked_services = [
                    svc for svc in emails if svc.id in checked_emails
                ]
                write(LEAVE_ALT_SCREEN)
                message = _send_selected(
                    checked_services,
                    profile,
                    db,
                    state_dir,
                    write,
                    input_fn,
                    getpass_fn,
                    sleep_fn,
                )
                write(ENTER_ALT_SCREEN)
                continue

            if key == "ENTER":
                if active == "Sweden" and sweden:
                    svc = sweden[selections["Sweden"]]
                    pw = manual_pathway(svc)
                    if pw is None:
                        message = f"{svc.id}: no manual pathway"
                    else:
                        guide = (svc, pw)
                        message = ""
                elif active == "Profile":
                    write(LEAVE_ALT_SCREEN)
                    profile, message = _edit_profile_field(
                        profile,
                        selections["Profile"],
                        state_dir,
                        input_fn,
                    )
                    write(ENTER_ALT_SCREEN)
                continue

            if key == "ESC":
                guide = None
                message = ""
                continue

        return 0
    except (EOFError, KeyboardInterrupt):
        return 0
    finally:
        try:
            write(LEAVE_ALT_SCREEN)
        except Exception:
            pass
