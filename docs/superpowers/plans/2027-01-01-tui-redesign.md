# nmtui-style TUI Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Replace the numbered line menu with a full-screen tabbed TUI for Swedish brokers (Home, Sweden, Email, Profile) while preserving all safety gates.

**Architecture:** Stdlib ANSI TUI: `tui_keys.py` (raw key input, injectable), `tui_render.py` (pure screen text), `tui.py` (state loop + actions). `cli.py` zero-args TTY branch calls `run_tui`; old `menu.py` removed.

**Tech Stack:** Python 3.11+ stdlib only (`termios`/`tty`/`select` Unix, `msvcrt` Windows, ANSI escapes); injectable i/o for tests.

**Spec:** `docs/superpowers/specs/2027-01-01-tui-redesign-design.md`

## Global Constraints

- Stdlib only, Python 3.11+; no new dependencies.
- No real emails/network/browser in tests: mock SMTP, inject `input_fn`, `getpass_fn`, `open_fn`, `sleep_fn`, `read_key`, `write`; socket safety net stays.
- Keep all safety gates: preview then exact typed `SEND` (no strip); limits 5/run, 5/day, 60s via existing `plan_requests`/`execute_email`; SMTP TLS rules; password via getpass never stored; never collect identity numbers; state outside repo.
- Menu/TUI never sends without exact SEND; manual ticks only change local state.
- All existing flags/behavior unchanged; `python -m unittest discover -s tests -v` green.
- Never modify research/, registries/ (except reading), never git push.
- Fictitious fixtures; small commits.

## Review Focus

1. Typing anything other than exact `SEND` (including `" SEND "`) must send nothing and create no pending/sending rows (Task 3).
2. Terminal state restored (cursor visible, alt screen off, raw mode off) on normal quit, EOF, KeyboardInterrupt and exceptions (Tasks 1-2).
3. Profile edit invalid input (bad email, control chars, non-int birth year) shows an error and leaves saved profile unchanged (Task 2).
4. Email tab Space toggles only, never triggers send; unselected services never appear in preview/send (Task 3).
5. `m` on a service with latest sent/manual_done maps to `removal_confirmed`; with no row creates manual_required then manual_done; no StateError traceback (Task 2).

---

### Task 1: Key decoding + screen renderers

**Files:**
- Create: `privacy_reclaim/tui_keys.py`
- Create: `privacy_reclaim/tui_render.py`
- Test: `tests/test_tui_keys.py`, `tests/test_tui_render.py`

**Interfaces:**
- `decode_key(data: bytes) -> str` (tui_keys): tokens `UP DOWN LEFT RIGHT TAB ENTER ESC SPACE BACKSPACE`, lowercase single printable chars ("q", "m", "s"), unknown → `""`. Maps `b"\x1b[A"/"[B"/"[C"/"[D"` and `b"\x1bOA/OB/OC/OD"`, `b"\t"`, `b"\r"`/`b"\n"`, `b" "`, `b"\x7f"`/`b"\x08"`, `b"\x1b"`.
- `read_key() -> str`: Unix uses termios raw read (ESC: wait ~0.05s via select for sequence continuation, else ESC); Windows uses msvcrt (`\x00`/`\xe0` prefix mapping H=UP P=DOWN K=LEFT M=RIGHT). On EOF/KeyboardInterrupt return `"q"`? No — return `"EOF"`; callers treat as quit. Keep raw mode restored per call.
- `tab_bar(active: str) -> str`; `home_lines(profile, services, latest) -> list[str]`; `sweden_lines(services, latest, selected) -> list[str]`; `guide_lines(service, pathway, guide_text, profile) -> list[str]`; `email_lines(services, latest, selected, checked) -> list[str]`; `profile_lines(profile, selected) -> list[str]`; all in tui_render; lines are plain strings, tests use substrings.
  - `latest` is `{service_id: {"state": state}}` from `db.history(profile_id)` last row. Done states `("manual_done","removal_confirmed")`.
  - Home text must include: program description, "Moe", "not legal advice", no account/telemetry, progress counts (done of total).

- [ ] **Step 1:** Write failing tests: decode all byte mappings incl. unknown; tab_bar brackets active; home_lines contains required phrases + progress; sweden_lines marks selected `>` and done `[x]`; email_lines respects checked ids; guide/profile lines contain expected fields.
- [ ] **Step 2:** `python -m unittest tests.test_tui_keys tests.test_tui_render -v` → FAIL (missing modules).
- [ ] **Step 3:** Implement `tui_keys.py`, `tui_render.py` minimal to pass.
- [ ] **Step 4:** Run the two test modules → PASS.
- [ ] **Step 5:** Commit `Add TUI key decoding and screen renderers`.

### Task 2: Core TUI loop (Home / Sweden / Guide / Profile), replace menu default

**Files:**
- Create: `privacy_reclaim/tui.py`
- Modify: `privacy_reclaim/cli.py` (import and zero-args call)
- Modify: `tests/test_cli.py` (patch new entry)
- Delete: `privacy_reclaim/menu.py`, `tests/test_menu.py`
- Test: `tests/test_tui.py`

**Interfaces:**
- `run_tui(services: list[Service], p: Profile, db: StateDB, state_dir: Path, input_fn=input, getpass_fn=getpass.getpass, open_fn=webbrowser.open, read_key=read_key, write=sys.stdout.write, sleep_fn=time.sleep) -> int`. Always returns 0 on normal quit/EOF/KeyboardInterrupt; restore terminal in `finally`.
- Helpers: `has_verified_email(service) -> bool`; `manual_pathway(service)` first self_service else first manual_form else None; `mark_done(service, p, db, latest, write)` mapping per old menu (no row → `record_request(manual_required)` + `complete_manual`; manual_required → complete_manual; sent/manual_done → confirm_removal; removal_confirmed → notice; other → notice).
- Tabs in Task 2: `Home`, `Sweden`, `Profile` (+ Email placeholder not yet; Task 3 adds Email tab). Keys: LEFT/RIGHT/TAB cycle tabs; UP/DOWN move; ENTER activate; ESC back from guide; q quit. Footer shows contextual keys.
- Sweden list = SE services without verified email (manual); rows from `sweden_lines`.
- Guide: `ENTER` calls `open_fn(pathway.endpoint)` and prints opened URL; `m` calls `mark_done`; `ESC` back.
- Profile: field list name, email, city, postal_code, country, birth_year; Enter prompts via `input_fn(f"{label} [{current or empty}]: ")`; blank keeps current; optional fields cleared by "-"; build new `Profile`, validate (ProfileError → message, don't save), `save_profile(new_profile, state_dir)`, update in-memory profile; never allow identity-number fields.
- CLI: `from .tui import run_tui`; zero-args TTY branch calls `run_tui(services, profile, db, state_dir=state_dir)`. Non-TTY/no-profile/corrupt-registry behavior unchanged. Update test_cli patches from `run_menu` to `run_tui` and assert state_dir passed too; update docstring names.
- Reads `db.history(p.profile_id)` each loop for latest states.

- [ ] **Step 1:** failing tests in tests/test_tui.py using a helper building fixture SE services (`load_registry("SE", Path("tests/fixtures"))`), profile, tmp StateDB, temp state_dir, scripted keys list (`key_iter = iter(keys); read_key=lambda: next(...)`), captured `write`; tests:
  - home content on q (Moe, not legal advice, Progress).
  - tab cycling shows Sweden list (Hitta/Eniro/Mrkoll) and excludes Ratsit/Merinfo.
  - Enter opens guide for first manual service; Enter calls open_fn with that pathway endpoint; m marks manual_done in DB; ESC+q rc 0.
  - mark_done seeded sent -> removal_confirmed; seeded removal_confirmed -> notice unchanged.
  - profile edit: navigate tab to Profile, edit Name via input_fn "Ny Namn", q → `load_profile(state_dir).name == "Ny Namn"`; invalid email input → error shown, stored email unchanged.
  - Output has ANSI enter/leave alternate screen; `read_key` forced EOF/KeyboardInterrupt (fake raises) still rc 0.
- [ ] **Step 2:** run tests → FAIL.
- [ ] **Step 3:** implement tui.py (without Email tab), wire cli, delete old menu files, update cli tests.
- [ ] **Step 4:** `python -m unittest tests.test_tui tests.test_cli -v` → PASS; remove test_menu references.
- [ ] **Step 5:** Commit `Add full-screen TUI with Home, Sweden, guide and profile tabs; make it default`.

### Task 3: Email tab with checkboxes + gated batch send + README

**Files:**
- Modify: `privacy_reclaim/tui.py`, `privacy_reclaim/tui_render.py` (already has email_lines)
- Modify: `README.md` (Quick start menu description)
- Test: `tests/test_tui.py` (add)

**Interfaces:**
- Add `Email` tab (tab order Home, Sweden, Email, Profile) listing verified-email services via `has_verified_email`. Space toggles checked id in `checked_emails`; selected index from list; s = send flow.
- `_send_selected(checked_services, p, db, state_dir, write, input_fn, getpass_fn, sleep_fn) -> str` (or inline) using:
  - if none checked → message "No services selected (Space toggles)".
  - `planned = plan_requests(checked_services, p, db, 5)`; email plans with skip_reason None; skip summary message for skipped.
  - if no plans → message; else `write(preview(plans, p, "auto"))`, then `typed = input_fn("Type SEND to authorize: ")`; if typed != "SEND" → cancel message, nothing sent.
  - SMTP settings: read `<state_dir>/settings.json` dict; host/port/username fallback to input_fn; password via getpass_fn; port int validation (bad → message, return); `SmtpConfig`; `execute_email(email_plans, p, db, config, password, "auto", sleep_fn=sleep_fn)`; return summary message `f"{sent} sent, {uncertain} uncertain, {failed} failed"`.
  - No email request rows before SEND (rely on execute_email).
  - Mocking in tests: patch `privacy_reclaim.workflow.send_message` to return `SendResult("sent","")` and `privacy_reclaim.tui.sleep_fn` inject; supply `settings.json` so no SMTP prompts.
- Tests: Email tab lists verified-email services (Ratsit/Merinfo) not manual ones; Space toggles only (read_key scripted; no preview); s with none selected shows hint; s with one selected shows preview and if input_fn types "SEND " (with space) nothing sent (`execute_email` / send_message not called; no sent rows); exact SEND sends only checked service (DB state sent, send_log 1) and unselected not sent; second s for same service handled by dedup/daily logic with message.
- README: replace old menu sentence ("Run with no arguments in a terminal to open the interactive Swedish menu") with a short interactive TUI description (tabs Home/Sweden/Email/Profile, arrow/Tab move, Space toggles email selection, Enter opens guide, m marks manual done, q quits). Remove any `d N`/old command mentions. Change nothing else.
- [ ] **Step 1:** write failing tests above.
- [ ] **Step 2:** run → FAIL.
- [ ] **Step 3:** implement + README update.
- [ ] **Step 4:** `python -m unittest tests.test_tui -v` → PASS; full suite → green.
- [ ] **Step 5:** Commit `Add TUI email tab with checked batch send; update README`.
