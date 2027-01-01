# TUI Email via mailto Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Replace TUI SMTP email sending with `mailto:` handoff to the default mail app; keep CLI SMTP unchanged.

**Architecture:** All changes in `privacy_reclaim/tui.py` + tests + README. Reuse `plan_requests`, `preview`, `templates.render_request`, `choose_language`, `StateDB.record_request`/`record_send`. No new network code.

**Spec:** `docs/superpowers/specs/2027-01-01-tui-mailto-design.md`

## Global Constraints

- Stdlib only; no new dependencies. No real emails/network/browser in tests.
- Only registry email endpoints can be recipients; never arbitrary addresses.
- Preserve dedup and daily/run limits through existing `plan_requests`/send_log.
- CLI SMTP behavior and TUI non-email safety gates unchanged.
- Full suite `python -m unittest discover -s tests -v` green.

### Task 1: mailto handoff

**Files:** Modify `privacy_reclaim/tui.py`; Test `tests/test_tui.py`; Modify `README.md`.

**Interfaces:**
- `open_mailto(url: str) -> None`: `os.startfile` on Windows; `open` on macOS; `xdg-open` on Linux; fallback `webbrowser.open`.
- `_open_mailto_selected(checked_services, p, db, write, input_fn, open_fn=open_mailto) -> str`:
  - empty selection → `"No services selected (Space toggles)"`.
  - `planned = plan_requests(checked_services, p, db, 5)`; keep `kind=="email"` and `skip_reason is None`; summarize skipped.
  - none → message; else `write(preview(planned, p, "auto"))`, prompt via `input_fn("Type OPEN to open N email(s) in your mail app, or anything else to cancel: ")`; if typed != `"OPEN"` → `"Not opened; nothing was marked"` and no DB rows.
  - For each plan: `lang=choose_language(plan.service,"auto")`, `subject, body = render_request(plan.service, plan.pathway, p, lang)`, build `mailto:{endpoint}?subject={quote(subject)}&body={quote(body)}`; call `open_fn(url)`; then `db.record_request(profile_id, service.id, country, pathway.type, pathway.endpoint, state="sent")` and `db.record_send()`.
  - Return f"Opened N email(s) in your mail app — press Send there".
  - Errors from `open_fn` → stop, return clean message without marking that one.
- Remove TUI SMTP imports/flow (`SmtpConfig`, `json`, `_load_settings`, `getpass`, `sleep_fn`, `execute_email`); `run_tui` no longer needs getpass/sleep args.
- Tests in `tests/test_tui.py`: list verified email; Space only toggles; no selection hint; cancel text does not call open_fn or write rows; `OPEN` calls open_fn with a `mailto:` URL whose decoded recipient equals the checked service endpoint, subject/body non-empty and encoded, only checked services (unselected absent); DB row state `sent` and send_log increments; second open attempt skipped by duplicate check; limits respected when seeded. Remove obsolete TUI SMTP tests (keep CLI SMTP tests untouched).
- README: update the TUI Email description to `mailto:` default mail app; note SMTP is CLI-only; keep SMTP CLI docs intact.
- [ ] Write failing tests; run `python -m unittest tests.test_tui -v` (FAIL); implement; run tests (PASS); full suite; commit "Send TUI emails via default mail app (mailto)".
