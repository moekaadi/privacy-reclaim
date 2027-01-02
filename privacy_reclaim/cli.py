"""CLI entry point with safety gates and command routing."""

from __future__ import annotations

import argparse
import getpass
import sys
import socket  # imported so tests can patch it
import smtplib  # imported so tests can patch it
import tempfile
from datetime import datetime
from pathlib import Path
from typing import NoReturn

from . import paths
from .registry import load_registry, resolve_services, RegistryError, SUPPORTED_COUNTRIES
from .profile import Profile, load_profile, save_profile, prompt_profile, ProfileError
from .safelog import close_logging, setup_logging
from .state import StateDB
from .tui import run_tui
from .workflow import plan_requests, preview, execute_email, record_manual
from .mailer import SmtpConfig


def _eprint(*args, **kwargs) -> None:
    """Print to stderr."""
    print(*args, file=sys.stderr, **kwargs)


def _load_settings(state_dir: Path) -> dict:
    """Load SMTP settings from settings.json, return empty dict if missing."""
    settings_path = state_dir / "settings.json"
    if not settings_path.exists():
        return {}
    try:
        import json
        raw = settings_path.read_text(encoding="utf-8")
        data = json.loads(raw)
        if not isinstance(data, dict):
            return {}
        return data
    except Exception:
        return {}


def demo_open(url: str) -> None:
    """Simulate opening a URL without touching a browser or mail app."""
    print(f"SIMULATED: would open {url}")


def _load_tui_services(reg_dir: Path) -> list:
    """Load SE, DK and US registries for the combined TUI service list."""
    services = []
    for country in ("SE", "DK", "US"):
        services.extend(load_registry(country, reg_dir))
    return services


def _run_demo(registry_dir: Path | None = None) -> int:
    """Run the TUI with a fictitious profile and a cleaned-up temp state dir."""
    reg_dir = registry_dir or paths.registry_dir()
    try:
        services = _load_tui_services(reg_dir)
    except RegistryError as exc:
        _eprint(f"error: could not load registry: {exc}")
        return 1
    profile = Profile(
        "Anna Exempelsson",
        "anna.exempelsson@example.com",
        city="Exempelstad",
        postal_code="123 45",
        country="Sweden",
        birth_year=1980,
    )
    with tempfile.TemporaryDirectory(prefix="privacy-reclaim-demo-") as tmp:
        state_dir = Path(tmp)
        setup_logging(state_dir)
        db = StateDB(state_dir / "state.db")
        try:
            return run_tui(services, profile, db, state_dir, open_fn=demo_open)
        finally:
            try:
                close_logging()
            finally:
                db.close()


def main(argv: list[str] | None = None, registry_dir: Path | None = None) -> int:
    """CLI main function. Returns 0 on success, 1 on runtime error, 2 on usage/safety refusal."""
    parser = argparse.ArgumentParser(
        description="Request removal of personal data from verified data brokers.",
        epilog="Dry-run/preview is default. Use --send to actually send (requires TTY + typed 'SEND'). "
               "Note: DE (Germany) is reserved and not accepted; use --dk for Denmark.",
    )
    
    # Country selection (mutually exclusive group with --all)
    country_group = parser.add_argument_group("country selection (required for send/preview/list)")
    country_group.add_argument(
        "--se", action="store_true", help="Swedish services"
    )
    country_group.add_argument(
        "--dk", action="store_true", help="Danish services"
    )
    country_group.add_argument(
        "--us", action="store_true", help="US services"
    )
    country_group.add_argument(
        "--eu", action="store_true", help="EU services (planned, registry empty)"
    )
    country_group.add_argument(
        "--all", action="store_true", help="All countries (SE+DK+US+EU)"
    )
    
    # Actions
    action_group = parser.add_mutually_exclusive_group()
    action_group.add_argument(
        "--list", action="store_true", help="List available services"
    )
    action_group.add_argument(
        "--status", action="store_true", help="Show request history"
    )
    action_group.add_argument(
        "--init", action="store_true", help="Create or update local profile"
    )
    
    # Send/preview
    parser.add_argument(
        "--dry-run", action="store_true", 
        help="Preview only, no sending (default when no --send)"
    )
    parser.add_argument(
        "--send", action="store_true",
        help="Actually send requests (requires TTY + typed authorization)"
    )
    parser.add_argument(
        "--limit", type=int, default=5,
        help="Maximum emails this run (1-5, default 5)"
    )
    parser.add_argument(
        "--demo", action="store_true",
        help="Try the TUI safely with a fictitious profile and temp state"
    )
    parser.add_argument(
        "--language", choices=["sv", "da", "en", "auto"], default="auto",
        help="Language override (default: auto)"
    )
    
    # Status commands
    parser.add_argument(
        "--confirm", metavar="SERVICE_ID",
        help="Mark removal confirmed for a service"
    )
    parser.add_argument(
        "--complete-manual", metavar="SERVICE_ID",
        help="Mark manual action completed"
    )
    parser.add_argument(
        "--resolve", nargs="+", metavar="SERVICE_ID",
        help="Resolve an uncertain delivery: --resolve SERVICE_ID sent|failed"
    )
    
    try:
        args = parser.parse_args(argv)
    except SystemExit as exc:
        code = exc.code
        return code if isinstance(code, int) else 2

    # --limit is validated for ALL modes (including --list/--status).
    if args.limit < 1 or args.limit > 5:
        _eprint("error: --limit must be between 1 and 5")
        return 2

    if args.demo:
        if not (sys.stdin.isatty() and sys.stdout.isatty()):
            _eprint("error: --demo requires interactive terminal")
            return 2
        return _run_demo(registry_dir)

    # Determine state directory
    state_dir = paths.ensure_state_dir()
    
    # Setup logging first
    logger = setup_logging(state_dir)
    
    # Recover interrupted sends
    db = StateDB(state_dir / "state.db")
    recovered = db.recover_interrupted()
    if recovered:
        logger.info("Recovered %d interrupted sends", recovered)
    
    try:
        # --- Status commands (no country required) ---
        profile = load_profile(state_dir)

        # Zero-args default: interactive full-screen TUI on a TTY.
        raw = sys.argv[1:] if argv is None else argv
        if not raw:
            if sys.stdin.isatty() and sys.stdout.isatty():
                if not profile:
                    try:
                        profile = prompt_profile(input, print)
                        save_profile(profile, state_dir)
                    except (ProfileError, EOFError, KeyboardInterrupt):
                        _eprint("Profile creation cancelled")
                        return 1
                reg_dir = registry_dir or paths.registry_dir()
                try:
                    services = _load_tui_services(reg_dir)
                except RegistryError as exc:
                    _eprint(f"error: could not load registry: {exc}")
                    return 1
                return run_tui(services, profile, db, state_dir=state_dir)
            # Non-TTY zero-args falls through to the existing no-country exit-2 path.
    
        if args.init:
            if not sys.stdin.isatty():
                _eprint("error: --init requires interactive terminal")
                return 2
            try:
                profile = prompt_profile(input, print)
                save_profile(profile, state_dir)
                print(f"Profile saved ({profile.profile_id[:8]}...)")
                return 0
            except (ProfileError, EOFError, KeyboardInterrupt):
                _eprint("Profile creation cancelled")
                return 1
    
        if args.complete_manual:
            if not profile:
                _eprint("error: no profile found, run --init first")
                return 1
            count = db.complete_manual(profile.profile_id, args.complete_manual)
            if count == 0:
                _eprint(f"error: no manual_required rows for {args.complete_manual}")
                return 1
            print(f"Marked {count} manual request(s) as completed")
            return 0
    
        if args.confirm:
            if not profile:
                _eprint("error: no profile found, run --init first")
                return 1
            count = db.confirm_removal(profile.profile_id, args.confirm)
            if count == 0:
                _eprint(f"error: no sent/manual_done rows for {args.confirm}")
                return 1
            print(f"Marked {count} request(s) as removal confirmed")
            return 0
    
        if args.resolve:
            if not profile:
                _eprint("error: no profile found, run --init first")
                return 1
            if len(args.resolve) != 2:
                _eprint("error: --resolve requires SERVICE_ID and outcome (sent|failed)")
                return 1
            service_id, outcome = args.resolve
            if outcome not in ("sent", "failed"):
                _eprint("error: --resolve outcome must be 'sent' or 'failed'")
                return 2
            count = db.resolve_uncertain(profile.profile_id, service_id, outcome)
            if count == 0:
                _eprint(f"error: no delivery_uncertain rows for {service_id}")
                return 1
            print(f"Resolved {count} uncertain delivery(ies) as {outcome}")
            return 0
    
        # --- Country selection validation ---
        if args.list or args.status:
            # list/status don't require country flags
            pass
        else:
            # For other commands, need country selection
            selected_countries = []
            if args.all:
                selected_countries = list(SUPPORTED_COUNTRIES)
            else:
                if args.se:
                    selected_countries.append("SE")
                if args.dk:
                    selected_countries.append("DK")
                if args.us:
                    selected_countries.append("US")
                if args.eu:
                    selected_countries.append("EU")
        
            if not selected_countries:
                _eprint("error: no country selected (use --se, --dk, --us, --eu or --all)")
                parser.print_usage(sys.stderr)
                return 2
    
        # --- List command ---
        if args.list:
            registry_dir = registry_dir or paths.registry_dir()
            print(f"{'id':20} {'name':30} {'country':7} {'methods':22} "
                  f"{'last_verified':13} {'status'}")
            for country in SUPPORTED_COUNTRIES:
                try:
                    services = load_registry(country, registry_dir)
                    if not services and country == "EU":
                        print("EU: planned, no verified services yet")
                        continue
                    for svc in services:
                        methods = ",".join(
                            dict.fromkeys(p.type for p in svc.pathways)
                        )
                        unverified = any(
                            (not p.verified)
                            for p in svc.pathways
                            if p.type == "email"
                        )
                        status_display = svc.status
                        if unverified:
                            status_display = f"{status_display} UNVERIFIED"
                        if svc.status != "active":
                            status_display = f"{status_display} INACTIVE"
                        print(f"{svc.id:20} {svc.display_name:30} "
                              f"{svc.country:7} {methods:22} "
                              f"{svc.last_verified:13} {status_display}")
                except RegistryError as e:
                    if country == "EU":
                        print("EU: planned, no verified services yet")
                    else:
                        _eprint(f"warning: could not load {country}: {e}")
            return 0
    
        # --- Status command ---
        if args.status:
            history = db.history(profile.profile_id if profile else None)
            if not history:
                _eprint("No request history")
                return 1
            for row in history:
                print(f"{row['service_id']:20} {row['country']:2} "
                      f"{row['request_type']:12} {row['state']:20} {row['updated_at']}")
            return 0
    
        # At this point we need a profile
        if not profile:
            _eprint("error: no profile found, run --init first")
            return 1
    
        # --- Load services for selected countries ---
        registry_dir = registry_dir or paths.registry_dir()
        try:
            services = resolve_services(selected_countries, registry_dir)
        except RegistryError as exc:
            _eprint(f"error: could not load registry: {exc}")
            return 1
    
        # Special handling for EU
        if "EU" in selected_countries:
            print("EU registry is planned but empty in MVP.")
            selected_countries = [c for c in selected_countries if c != "EU"]
            if not selected_countries:
                return 0
    
        if not services:
            _eprint("No active services found for selected countries")
            return 1
    
        # --- Plan requests ---
        planned = plan_requests(services, profile, db, args.limit)
    
        # Filter for execution
        email_plans = [p for p in planned if p.kind == "email" and p.skip_reason is None]
        manual_plans = [p for p in planned if p.kind == "manual" and p.skip_reason is None]
    
        # --- Preview/dry-run (default) ---
        if not args.send or args.dry_run:
            if args.dry_run and args.send:
                print("Note: --dry-run beats --send, preview only")
        
            preview_text = preview(planned, profile, args.language)
            print(preview_text)
            # Dry-run/preview must write ZERO DB rows (no record_manual here).
            return 0
    
        # --- Send with authorization ---
        if not sys.stdin.isatty():
            _eprint("error: --send requires interactive terminal")
            return 2
    
        # Show preview first
        preview_text = preview(planned, profile, args.language)
        print(preview_text)
    
        # Authorization (must equal EXACTLY "SEND"; no stripping)
        try:
            typed = input("Type SEND to authorize: ")
        except (EOFError, KeyboardInterrupt):
            _eprint("\nSend cancelled")
            return 0
    
        if typed != "SEND":
            _eprint("Send not authorized")
            return 0
    
        # Record manual requests first
        if manual_plans:
            record_manual(manual_plans, profile, db)
            print(f"Recorded {len(manual_plans)} manual request(s)")
    
        # Skip if no email plans
        if not email_plans:
            print("No email requests to send")
            return 0
    
        # Get SMTP settings
        settings = _load_settings(state_dir)
        try:
            host = settings.get("host") or input("SMTP host: ").strip()
            try:
                port = int(settings.get("port") or input("SMTP port (587): ") or "587")
            except (TypeError, ValueError):
                _eprint("error: invalid SMTP port")
                return 1
            username = settings.get("username") or input("SMTP username: ").strip()
            password = getpass.getpass("SMTP password: ")
        except (EOFError, KeyboardInterrupt):
            _eprint("\nSend cancelled")
            return 0
    
        config = SmtpConfig(host, port, username)
    
        # Execute
        print(f"Sending {len(email_plans)} email request(s)...")
        result = execute_email(email_plans, profile, db, config, password, args.language)
    
        print(f"Result: {result.get('sent', 0)} sent, "
              f"{result.get('delivery_uncertain', 0)} uncertain, "
              f"{result.get('failed', 0)} failed")
    
        return 0 if result.get("failed", 0) == 0 else 1
    finally:
        db.close()
