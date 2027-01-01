"""Interactive Swedish checklist menu over the existing registry and state."""

from __future__ import annotations

import webbrowser
from typing import Callable

from .profile import Profile
from .registry import Service
from .state import StateDB

DONE_STATES = ("manual_done", "removal_confirmed")

_FILTERS = ("all", "todo", "done")

_HEADER = "Commands: N open · d N done · f filter · q quit"


def _removal_url(service: Service) -> str | None:
    """Return the first self-service URL, else first manual form URL, else None."""
    for pathway_type in ("self_service", "manual_form"):
        for pathway in service.pathways:
            if pathway.type == pathway_type:
                return pathway.endpoint
    return None


def _manual_pathway(service: Service):
    """Return the first manual-capable pathway (self_service or manual_form)."""
    for pathway_type in ("self_service", "manual_form"):
        for pathway in service.pathways:
            if pathway.type == pathway_type:
                return pathway
    return None


def _latest_states(db: StateDB, profile_id: str) -> dict[str, dict]:
    """Map service_id -> the latest history row for that profile."""
    latest: dict[str, dict] = {}
    for row in db.history(profile_id):
        latest[row["service_id"]] = row
    return latest


def run_menu(
    services: list[Service],
    p: Profile,
    db: StateDB,
    input_fn: Callable[[str], str] = input,
    print_fn: Callable[..., None] = print,
    open_fn: Callable[[str], object] = webbrowser.open,
) -> int:
    """Run the interactive checklist. Always returns 0 on quit/EOF."""
    state_filter = "all"
    try:
        while True:
            latest = _latest_states(db, p.profile_id)
            print_fn(_HEADER)
            print_fn(f"Filter: {state_filter}")
            shown = 0
            for idx, service in enumerate(services, start=1):
                state = latest.get(service.id, {}).get("state", "not started")
                is_done = state in DONE_STATES
                if state_filter == "todo" and is_done:
                    continue
                if state_filter == "done" and not is_done:
                    continue
                shown += 1
                print_fn(f"  {idx}. {service.id} — {service.display_name} [{state}]")
            if shown == 0:
                print_fn("  (no services in this view)")
            print_fn("")

            command = input_fn("> ")
            if not isinstance(command, str):
                command = str(command)
            command = command.strip()

            if command == "q":
                return 0
            if command == "f":
                current = _FILTERS.index(state_filter)
                state_filter = _FILTERS[(current + 1) % len(_FILTERS)]
                continue
            if command == "d":
                print_fn("Usage: d N (mark service N done)")
                continue
            if command.startswith("d "):
                number = command[2:].strip()
                try:
                    index = int(number)
                except ValueError:
                    index = 0
                if index < 1 or index > len(services):
                    print_fn(f"Invalid service number: {number!r}")
                    continue
                _mark_done(services[index - 1], p, db, latest, print_fn)
                continue
            if command == "d":
                print_fn("Invalid command: specify a service number, e.g. d 1")
                continue
            try:
                index = int(command)
            except ValueError:
                print_fn(f"Unknown command: {command!r}")
                continue
            if index < 1 or index > len(services):
                print_fn(f"Invalid service number: {command!r}")
                continue
            service = services[index - 1]
            url = _removal_url(service)
            if url is None:
                print_fn(f"No removal URL available for {service.id}")
                continue
            open_fn(url)
            print_fn(f"Opened {url}")
            print_fn(f"Identity: {p.name} <{p.email}>")
    except (EOFError, KeyboardInterrupt):
        return 0


def _mark_done(
    service: Service,
    p: Profile,
    db: StateDB,
    latest: dict[str, dict],
    print_fn: Callable[..., None],
) -> None:
    """Advance a service toward done based on its latest state, without StateError."""
    row = latest.get(service.id)
    if row is None:
        pathway = _manual_pathway(service)
        request_type = pathway.type if pathway is not None else "manual_form"
        endpoint = (
            pathway.endpoint if pathway is not None else service.website
        )
        db.record_request(
            p.profile_id,
            service.id,
            service.country,
            request_type,
            endpoint,
            state="manual_required",
        )
        db.complete_manual(p.profile_id, service.id)
        print_fn(f"{service.id}: marked manual_done")
        return

    state = row["state"]
    if state == "manual_required":
        db.complete_manual(p.profile_id, service.id)
        print_fn(f"{service.id}: marked manual_done")
    elif state in ("sent", "manual_done"):
        db.confirm_removal(p.profile_id, service.id)
        print_fn(f"{service.id}: marked removal_confirmed")
    elif state == "removal_confirmed":
        print_fn(f"{service.id}: already removal_confirmed")
    else:
        print_fn(f"{service.id}: latest state is {state}; no done action")
