"""Full-screen tabbed TUI over the existing registry, profile and state DB."""

from __future__ import annotations

from dataclasses import replace
import os
import shutil
import subprocess
import sys
import time
import webbrowser
from pathlib import Path
from typing import Callable
from urllib.parse import quote

from .manual import render_guide
from .profile import Profile, ProfileError, save_profile
from .registry import Service
from .state import StateDB
from .templates import render_request
from .tui_keys import read_key as default_read_key
from .tui_render import (
    COUNTRY_TABS,
    PROFILE_FIELD_LABELS,
    SECTION_EMAIL,
    SECTION_SELF,
    TABS,
    country_lines,
    frame_screen,
    guide_lines,
    home_lines,
    profile_lines,
    tab_bar,
    tab_rows,
)
from .workflow import plan_requests, preview

ENTER_ALT_SCREEN = "\x1b[?1049h\x1b[?25l"
LEAVE_ALT_SCREEN = "\x1b[?25h\x1b[?1049l"
CLEAR_SCREEN = "\x1b[2J\x1b[H"
SHOW_CURSOR = "\x1b[?25h"
HIDE_CURSOR = "\x1b[?25l"

DONE_STATES = ("manual_done", "removal_confirmed")
MAILTO_OPEN_DELAY = 1.5


def has_verified_email(service: Service) -> bool:
    """True when the service has a verified email pathway."""
    return any(
        pw.type == "email" and pw.verified for pw in service.pathways
    )


def manual_pathway(service: Service):
    """Return the first verified self_service, else verified manual_form."""
    for pathway_type in ("self_service", "manual_form"):
        for pathway in service.pathways:
            if pathway.type == pathway_type and pathway.verified:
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
    if row is None or row["state"] == "failed":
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


def _webbrowser_open(url: str) -> None:
    if not webbrowser.open(url):
        raise RuntimeError("could not open default mail app")


def open_mailto(url: str) -> None:
    """Hand a mailto: URL to the OS default mail handler."""
    if sys.platform.startswith("win"):
        os.startfile(url)  # type: ignore[attr-defined]
    elif sys.platform == "darwin":
        subprocess.run(["open", url], check=True)
    elif sys.platform.startswith("linux"):
        try:
            subprocess.run(["xdg-open", url], check=True)
        except (FileNotFoundError, OSError, subprocess.CalledProcessError):
            _webbrowser_open(url)
    else:
        _webbrowser_open(url)


def ask_language(
    input_fn: Callable[[str], str],
    write: Callable[[str], object] | None = None,
    first: str = "sv",
) -> str | None:
    """Ask for the local language/English; return 'sv'/'da'/'en' or None.

    ``first`` is the local language offered as choice 1: 'sv' (Svenska) or
    'da' (Dansk). Choice 2 is always English.
    """
    if first not in ("sv", "da"):
        first = "sv"
    first_label = "Svenska" if first == "sv" else "Dansk"
    prompt = f"1) {first_label}  2) English [{first_label}]: "
    while True:
        try:
            if write is not None:
                write(prompt)
                typed = input_fn("")
            else:
                typed = input_fn(prompt)
        except (EOFError, KeyboardInterrupt):
            return None
        if typed is None:
            typed = ""
        value = str(typed).strip().lower()
        if value in ("", "1", first, first[0], first_label.lower()):
            return first
        if value in ("2", "en", "e", "english"):
            return "en"
        if value == "q":
            return None
        hint = f"Choose 1 ({first_label}) or 2 (English), or q to cancel.\n"
        if write is not None:
            write(hint)
        else:
            print(hint, end="")


def _open_mailto_selected(
    checked_services: list[Service],
    p: Profile,
    db: StateDB,
    write: Callable[[str], object],
    input_fn: Callable[[str], str],
    lang: str = "sv",
    open_fn: Callable[[str], object] = open_mailto,
    sleep_fn: Callable[[float], object] = time.sleep,
) -> str:
    """Preview checked services, require OPEN or 1, then open mailto links."""
    if not checked_services:
        return "No services selected (Space toggles)"

    planned = plan_requests(checked_services, p, db, 5)
    # Already-sent services can still be reopened in the mail app manually;
    # only non-duplicate limits (daily/run) block opening.
    email_plans = [
        replace(plan, skip_reason=None)
        for plan in planned
        if plan.kind == "email" and plan.skip_reason in (None, "duplicate")
    ]
    skipped = [
        plan for plan in planned
        if plan.skip_reason not in (None, "duplicate")
    ]
    skip_summary = ", ".join(
        f"{plan.service.id} ({plan.skip_reason})" for plan in skipped
    )
    if not email_plans:
        if skip_summary:
            return f"No email requests to open: {skip_summary}"
        return "No email requests to open"

    write(preview(email_plans, p, lang))
    if skip_summary:
        write(f"Skipped: {skip_summary}\n")

    try:
        typed = input_fn(
            f"Press 1 or type OPEN to open {len(email_plans)} email(s) in your "
            "mail app, or anything else to cancel: "
        )
    except (EOFError, KeyboardInterrupt):
        return "Not opened; nothing was marked"
    if typed is None or str(typed).strip().lower() not in ("open", "1", "y", "yes", "o"):
        return "Not opened; nothing was marked"

    opened = 0
    for idx, plan in enumerate(email_plans):
        subject, body = render_request(
            plan.service, plan.pathway, p, lang
        )
        url = (
            f"mailto:{plan.pathway.endpoint}"
            f"?subject={quote(subject, safe='')}&body={quote(body, safe='')}"
        )
        try:
            open_fn(url)
        except Exception as exc:
            if opened:
                return (
                    f"Could not open mail app: {type(exc).__name__}; "
                    f"{opened} email(s) opened"
                )
            return (
                f"Could not open mail app: {type(exc).__name__}; "
                "nothing was opened"
            )
        db.record_request(
            p.profile_id,
            plan.service.id,
            plan.service.country,
            plan.pathway.type,
            plan.pathway.endpoint,
            state="opened",
        )
        opened += 1
        if idx < len(email_plans) - 1:
            sleep_fn(MAILTO_OPEN_DELAY)

    return (
        f"Opened {opened} email(s) in your mail app — "
        "mark each as sent with m when done"
    )


def _terminal_size() -> tuple[int, int]:
    size = shutil.get_terminal_size(fallback=(80, 24))
    return size.columns, size.lines


def run_tui(
    services: list[Service],
    p: Profile,
    db: StateDB,
    state_dir: Path,
    input_fn: Callable[[str], str] = input,
    open_fn: Callable[[str], object] = open_mailto,
    read_key: Callable[[], str] = default_read_key,
    write: Callable[[str], object] = sys.stdout.write,
    size_fn: Callable[[], tuple[int, int]] = _terminal_size,
    sleep_fn: Callable[[float], object] = time.sleep,
) -> int:
    """Run the interactive TUI. Always returns 0 on quit/EOF/interrupt."""
    tabs = list(TABS)
    active = "Home"
    selections = {
        "Sweden": 0,
        "Denmark": 0,
        "International": 0,
        "Profile": 0,
    }
    checked_emails: set[str] = set()
    guide = None
    message = ""
    profile = p
    lang: str | None = None

    def _ask_for_tab(tab: str) -> str | None:
        """Prompt for a country tab's language; International is English."""
        if tab == "International":
            return "en"
        first = "sv" if tab == "Sweden" else "da"
        return ask_language(input_fn, write=write, first=first)

    try:
        write(ENTER_ALT_SCREEN)
        while True:
            latest = _latest_states(db, profile.profile_id)
            rows_by_tab = {
                tab: tab_rows(services, tab) for tab in COUNTRY_TABS
            }
            rows = rows_by_tab.get(active, [])
            if active in rows_by_tab:
                if rows:
                    selections[active] %= len(rows)
                else:
                    selections[active] = 0
            selections["Profile"] %= len(PROFILE_FIELD_LABELS)

            header = "privacy-reclaim"
            if lang is not None:
                lang_label = {"sv": "Svenska", "da": "Dansk", "en": "English"}.get(
                    lang, lang
                )
                header += f" · Language: {lang_label}"

            lines = [tab_bar(active), ""]
            if guide is not None:
                guide_service, guide_pathway, guide_lang = guide
                guide_text = render_guide(
                    guide_service, guide_pathway, guide_lang
                )
                lines.extend(
                    guide_lines(guide_service, guide_pathway, guide_text, profile)
                )
                if message:
                    lines.extend(["", message])
                footer = "Enter open website · m mark done · Esc back · q quit"
            else:
                if active == "Home":
                    lines.extend(home_lines(profile))
                    footer = "Left/Right/Tab switch tab · q quit"
                elif active == "Profile":
                    lines.extend(profile_lines(profile, selections["Profile"]))
                    footer = (
                        "Up/Down select · Enter edit field · "
                        "Left/Right/Tab switch tab · q quit"
                    )
                else:
                    lines.extend(
                        country_lines(
                            rows,
                            latest,
                            selections[active],
                            checked_emails,
                        )
                    )
                    footer = (
                        "Up/Down select · Space toggle email · "
                        "s preview & open · m mark sent · Enter open guide · "
                        "Left/Right/Tab switch tab · q quit"
                    )
                if message:
                    lines.extend(["", message])

            width, height = size_fn()
            frame = frame_screen(lines, footer, width, height, header=header)
            write(CLEAR_SCREEN + "\n".join(frame) + "\n")

            key = read_key()
            if key in ("q", "EOF"):
                break

            if guide is not None:
                guide_service, guide_pathway, _guide_lang = guide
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
                if active in rows_by_tab:
                    if rows:
                        selections[active] = (
                            selections[active] + delta
                        ) % len(rows)
                elif active == "Profile":
                    selections["Profile"] = (
                        selections["Profile"] + delta
                    ) % len(PROFILE_FIELD_LABELS)
                continue

            if key == "SPACE" and active in rows_by_tab and rows:
                section, svc = rows[selections[active]]
                if section == SECTION_EMAIL:
                    if svc.id in checked_emails:
                        checked_emails.remove(svc.id)
                    else:
                        checked_emails.add(svc.id)
                continue

            if key == "s" and active in rows_by_tab:
                checked_services = [
                    svc
                    for section, svc in rows
                    if section == SECTION_EMAIL and svc.id in checked_emails
                ]
                if not checked_services:
                    message = "No services selected (Space toggles)"
                    continue
                write(CLEAR_SCREEN + SHOW_CURSOR)
                chosen = _ask_for_tab(active)
                write(HIDE_CURSOR)
                if chosen is None:
                    message = "Language selection cancelled; nothing was marked"
                else:
                    lang = chosen
                    write(CLEAR_SCREEN + SHOW_CURSOR)
                    message = _open_mailto_selected(
                        checked_services,
                        profile,
                        db,
                        write,
                        input_fn,
                        lang=chosen,
                        open_fn=open_fn,
                        sleep_fn=sleep_fn,
                    )
                    write(HIDE_CURSOR)
                continue

            if key == "m" and active in rows_by_tab and rows:
                section, svc = rows[selections[active]]
                if section == SECTION_EMAIL:
                    row = latest.get(svc.id)
                    if row is not None and row.get("state") == "opened":
                        db.mark_sent(profile.profile_id, svc.id)
                        db.record_send()
                        message = f"{svc.id}: marked sent"
                    else:
                        message = "no opened email to mark sent"
                continue

            if key == "ENTER":
                if active in rows_by_tab and rows:
                    section, svc = rows[selections[active]]
                    if section == SECTION_SELF:
                        pw = manual_pathway(svc)
                        if pw is None:
                            message = f"{svc.id}: no manual pathway"
                        else:
                            write(CLEAR_SCREEN + SHOW_CURSOR)
                            chosen = _ask_for_tab(active)
                            write(HIDE_CURSOR)
                            if chosen is None:
                                message = (
                                    "Language selection cancelled; "
                                    "no guide opened"
                                )
                            else:
                                lang = chosen
                                guide = (svc, pw, chosen)
                                message = ""
                elif active == "Profile":
                    write(CLEAR_SCREEN + SHOW_CURSOR)
                    profile, message = _edit_profile_field(
                        profile,
                        selections["Profile"],
                        state_dir,
                        input_fn,
                    )
                    write(HIDE_CURSOR)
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
