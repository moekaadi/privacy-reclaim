# Design: Interactive Swedish menu as default + one-line bootstrap

Date: 2027-01-01 · Status: awaiting approval · Scope: testing phase, lean

## Intent

Make the manual BankID round a guided checklist: run the program with no
arguments, see the 5 Swedish brokers, press a number to open the official
removal page in the default browser, sign with BankID there, come back and
tick it done, filter what's left. Keep the entire existing MVP unchanged.

## Goals

- No-args default = interactive numbered menu (pure stdlib), Swedish services only.
- One paste-able command runs it without cloning (bootstrap `run.py`).
- Ticks reuse the existing state machine; `--status` keeps working.

## Non-goals (this round)

- curses TUI, DK/US menus, form pre-fill (no verified URL params exist),
  clipboard integration, zipapp/packaging (release later), any change to the
  email send flow or its safety gates.

## Approaches considered

1. One-line bootstrap `run.py` (curl | python3) — **picked by user** for testing.
2. Single-file zipapp on GitHub Releases — safer/pinned; deferred to public release.
3. `uvx --from git+…` — needs uv + packaging; rejected (lean/stdlib).

Interaction style: numbered menu (user picked #2 over curses): pure stdlib,
cross-platform, testable without a real TTY.

## Design

### Menu (`privacy_reclaim/menu.py`, new)

- Entry: `python privacy_reclaim.py` with **zero args** AND stdin+stdout TTY →
  Swedish menu. Zero args non-TTY → existing exit 2. Any flag present →
  existing behavior, untouched.
- Requires a profile (same as request flows): none → exit 1 "run --init first".
- Screen: numbered list of the 5 SE services with per-service state from the
  state DB (no row = "not started") and a one-line header of commands.
  Selected service shows the profile name/email for copy-paste (no pre-fill).
- Keys: `N`+Enter = open that service's official removal page via
  `webbrowser.open` (self-service URL preferred, else first manual-form URL;
  never an email action); `d N` = tick done; `f` = cycle filter all → todo →
  done; `q` = quit. Unknown input → one-line hint, no crash.
- Done-tick mapping (controller call): no row → create `manual_required` then
  `manual_done` (reuses existing APIs); `manual_required` → `manual_done`;
  `sent` or `manual_done` → `removal_confirmed`; already confirmed → notice.
  todo = states other than manual_done/removal_confirmed; done = those two.
- No email is ever sent from the menu; browser opening is user-initiated.
- Loop takes injectable `input_fn`/`print_fn`/`open_fn` for tests (same pattern
  as `prompt_profile`).

### Bootstrap (`run.py`, repo root, new)

- Stdlib only. Downloads
  `https://github.com/moekaadi/privacy-reclaim/archive/refs/heads/main.tar.gz`
  (HTTPS, default cert validation) into `~/.cache/privacy-reclaim/`, extracts
  safely (tarfile data filter / member checks on 3.11), then launches the
  interactive menu in-process. Prints each step; re-run reuses/refreshes cache.
- Documented one-liners (README, short):
  Linux/macOS `curl -fsSL https://raw.githubusercontent.com/moekaadi/privacy-reclaim/main/run.py | python3 -`
  Windows `python -c "import urllib.request as u;exec(u.urlopen('https://raw.githubusercontent.com/moekaadi/privacy-reclaim/main/run.py').read())"`
- Trust note in README: piping remote code runs repo code; own repo, HTTPS,
  short auditable script. Works only after the user pushes main.
- Cache dir is separate from state (`~/.privacy-reclaim` untouched).

### Docs

Minimal: README quickstart gains the no-args default + the two one-liners.
No new doc files.

## Constraints

Stdlib only, Python 3.11+; no real emails or network in tests (mock
webbrowser/urllib + existing socket safety net); fictitious fixtures;
state outside repo; never push; small local commits.

## Acceptance criteria

1. Zero args + TTY + profile → SE menu; zero args non-TTY → exit 2; every
   existing flag and all 155 existing tests unchanged and green.
2. Menu: number opens the right official URL (mocked), name/email shown,
   `d N` produces the state mappings above (verified via StateDB), `f`
   filters, `q` exits 0, bad input doesn't crash.
3. `run.py`: mocked download+extract launches the menu; unsafe tar members
   rejected; no network in tests.
4. Full suite green; README one-liners present; worker reports real output.

## Left to the builder

Exact screen layout/wording, helper decomposition, test file organization,
cache refresh details (etag/mtime vs always-re-download — pick simple+safe).
