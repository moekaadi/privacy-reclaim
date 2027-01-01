# Design: TUI polish, language choice, and simulator

Date: 2027-01-01 · Approved in chat

## Intent

Make the TUI look and feel like a full-screen terminal app, let English-speaking
users choose English or Swedish for Swedish broker guides and emails, and add
a safe `--demo` simulator documented as a one-line direct-run link at the end
of README.

## 1. Full-screen framed TUI

- Draw a full-screen frame each render: colored title bar, tab bar, bordered
  content area (fills the terminal), footer pinned at the bottom, active tab
  reverse video (existing).
- Use `shutil.get_terminal_size()`; inject `size_fn` into `run_tui` for tests
  (default returns terminal cols/lines with fallback 80x24).
- Truncate lines that exceed width; pad lines to width and content to height
  so the frame fills the screen. Use ASCII-safe or UTF-8 box characters, ANSI
  colors consistent with existing escapes.
- No safety behavior change.

## 2. Language prompt (sv / en)

- First time a manual guide is opened or selected emails are opened, leave the
  TUI screen and prompt once: `1) Svenska  2) English` (blank = Svenska).
  Choice kept for the session and shown in the top bar.
- Manual guide: render_guide(service, pathway, "sv"|"en").
- Mailto: subject/body rendered with lang "sv"|"en" via render_request; preview
  and mailto URLs use that language.
- Cancel/EOF on language prompt aborts that action safely (no guide, no mail
  open, no rows).

## 3. Simulator (`--demo`)

- CLI flag `--demo` (TTY only, exits 2 otherwise): starts the TUI with a
  fictitious in-memory profile (Anna Exempelsson / example.com), temp state
  directory cleaned up on exit, and the real SE registry. Never touches
  `~/.privacy-reclaim`.
- `open_fn` in demo prints `SIMULATED: would open <url>` and does not open any
  browser or mail app. No network, no SMTP, no real sends.
- README end section **Simulator** with direct one-liner:
  `curl -fsSL https://raw.githubusercontent.com/moekaadi/privacy-reclaim/main/run.py | python3 - --demo`
  plus Windows curl-to-file variant and cloned `python privacy_reclaim.py --demo`.
  Works via run.py argument forwarding already present.

## Constraints

Stdlib only; no new dependencies; existing tests and safety gates remain green;
mocked i/o in tests; never push.
