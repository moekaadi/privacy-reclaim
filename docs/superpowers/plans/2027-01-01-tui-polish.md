# TUI Polish Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Full-screen framed TUI, sv/en choice for guides and emails, and a safe `--demo` simulator documented at the end of README.

**Architecture:** Changes in `tui_render.py` (frame helper), `tui.py` (size_fn, language state/prompt, demo-compatible open_fn), `cli.py` (`--demo`), README. Tests inject terminal size/input.

**Spec:** `docs/superpowers/specs/2027-01-01-tui-polish-design.md`

## Global Constraints

- Stdlib only (Python 3.11+); no new dependencies.
- No real emails/network/browser in tests; inject read_key/write/input_fn/open_fn/size_fn.
- Keep all existing safety gates: exact OPEN gate, registry-only recipients, dedup/limits, CLI SMTP untouched.
- Simulator must not touch the user's real state dir, must use a temp dir cleaned on exit, and must not open external browser/mail.
- `python -m unittest discover -s tests -v` fully green; never git push.

### Task 1: Full-screen frame

**Files:** Modify `privacy_reclaim/tui_render.py`, `privacy_reclaim/tui.py`, `tests/test_tui_render.py`, `tests/test_tui.py`.
**Interfaces:**
- `frame_screen(content: list[str], footer: str, width: int, height: int, header: str | None = None) -> list[str]` in tui_render: returns exactly `height` visual lines, each padded/truncated to width; draws a colored title/header, bordered content, and footer at bottom. ANSI codes don't count toward width (strip when measuring). Minimum size: graceful fallback if width < 40 or height < 10 (still returns height lines).
- `run_tui(..., size_fn=lambda: (shutil.get_terminal_size(fallback=(80,24)).columns, ...lines))`; each loop writes CLEAR_SCREEN + frame lines. Existing content text must remain searchable in output.
- Tests: 80x24 frame returns 24 lines and contains content/footer; truncation of long line; padding; tiny terminal fallback; existing TUI tests updated if needed (still asserting real behavior).

- [ ] Write failing tests; implement; full suite; commit "Make TUI full-screen with framed layout".

### Task 2: English/Swedish prompt

**Files:** Modify `privacy_reclaim/tui.py`, `privacy_reclaim/tui_render.py` (top bar language indicator optional), `tests/test_tui.py`.
**Interfaces:**
- `ask_language(input_fn, write=None) -> str | None` (or helper in tui.py): accepts "1"/"sv"/"s"/"svenska" → "sv"; "2"/"en"/"e"/"english" → "en"; blank → "sv"; invalid loops with a hint; EOF/KeyboardInterrupt/`"q"` → None.
- `run_tui` tracks `lang: str | None = None`; on first guide open (Enter on Sweden) or first email `s` (when checked list non-empty) leaves alt screen (`LEAVE_ALT_SCREEN`), calls ask_language if None, re-enters; if None → cancel message, no action. Store choice for session; show e.g. "Language: Svenska"/"English" in frame header once chosen.
- Guide: `render_guide(service, pathway, lang or "sv")`. Email `_open_mailto_selected(..., lang)` uses `render_request(..., lang)` and preview(..., lang); update signature.
- Tests: prompt appears once; choosing 2 renders English guide/English email subject/body; second action does not re-prompt; cancel leads to no open/no DB rows; Spanish? no only sv/en. Update existing tests to supply language input where they open guide/email.

- [ ] TDD; run tests; commit "Ask Swedish/English for TUI guides and email; remember session choice".

### Task 3: --demo simulator + README section

**Files:** Modify `privacy_reclaim/cli.py`, `tests/test_cli.py`, `README.md` (append Simulator section).
**Interfaces:**
- argparse `--demo` store_true; handled early in `main` before real state dir creation: require TTY (else exit 2), create `tempfile.TemporaryDirectory(prefix="privacy-reclaim-demo-")` as state_dir, setup logging there, `Profile("Anna Exempelsson","anna.exempelsson@example.com", city="Exempelstad", postal_code="123 45", country="Sweden", birth_year=1980)`, load real SE registry, `db=StateDB(state_dir/"state.db")`, `run_tui(services, profile, db, state_dir, open_fn=demo_open)` where `demo_open(url)` prints `SIMULATED: would open {url}`; cleanup db.close + tempdir in finally; no real state dir touched; no network/browser.
- Tests: `--demo` non-TTY → rc 2, no run_tui; TTY with patched `run_tui` asserts fictional profile, state dir is a temp path (not PRIVACY_RECLAIM_HOME), open_fn simulation prints SIMULATED; cleanup removes temp dir; existing tests unchanged.
- README end: heading `## Simulator (try it safely)` with Linux/macOS one-liner `curl -fsSL https://raw.githubusercontent.com/moekaadi/privacy-reclaim/main/run.py | python3 - --demo`, Windows PowerShell/cmd curl-to-file then `python run.py --demo`, and cloned `python privacy_reclaim.py --demo`; note fictitious profile, simulated opens, temp state, no real data/emails.
- [ ] TDD; run full suite; commit "Add --demo simulator and README simulator section".
