# Design: nmtui-style interactive TUI for Swedish brokers

Date: 2027-01-01 · Approved in chat (sketch)

## Intent

Replace the numbered line menu with a full-screen, keyboard-driven TUI
(`nmtui`-like) that ordinary people can use without typing commands. Keep all
existing safety rules and the existing CLI flags.

## Goals

- Tabs: **Home**, **Sweden**, **Email**, **Profile**; arrow keys/Tab move,
  Enter activates, Esc backs out, q quits.
- Home explains the program, author ("Moe"), local-only/no account, and that
  it is not legal advice; shows progress (done / to-do).
- Sweden lists the Swedish manual services. Enter opens the existing manual
  guidance with an easy **Open website** and **Mark as done** (`m`) — no
  `d 1` commands.
- Email lists the Swedish verified-email services with checkboxes (Space
  toggles). `s` previews the selected emails and requires typing exactly
  `SEND` before anything is sent (same limits, dedup, SMTP rules as CLI).
- Profile edits the existing profile fields and saves them safely.

## Non-goals

- No DK/US/EU screens, no new dependencies, no email pre-fill, no automatic
  BankID, no changes to CLI flags, no new legal/content claims beyond README.
- No removal of existing safeguards: dry-run/preview, explicit SEND, 5/run,
  5/day, 60s interval, no identity numbers, state outside repo.

## Approaches

1. **ANSI full-screen TUI on stdlib** — raw key input via `termios` (Unix) and
   `msvcrt` (Windows), alternate screen, redraw frames. Cross-platform with
   zero dependencies. **Chosen.**
2. `curses` — nicer drawing API but requires `windows-curses` on Windows;
   violates stdlib-only. Rejected.
3. Keep the line menu — rejected by the user.

## Screens & keys

Top bar: `[Home] Sweden Email Profile` + `Quit` hint. Bottom bar shows the
contextual keys.

- **Home**: static intro (what it does, by Moe, local only, not legal advice)
  + progress from state DB.
- **Sweden**: list of manual services (no verified email): Hitta, Eniro,
  Mrkoll. Each row shows `[ ]`/`[x]` done marker + name + method. Enter opens
  the guide screen. Email-capable services live in the Email tab.
- **Guide**: existing `render_guide` text + identity line for copy-paste;
  keys: Enter = open official URL, `m` = mark done, Esc = back. Done uses the
  existing mappings (no row → manual_required → manual_done; manual_required →
  manual_done; sent/manual_done → removal_confirmed).
- **Email**: list of services with a verified email pathway (Ratsit, Merinfo),
  checkboxes (Space), current request status. `s` = preview selected; if any,
  leave full screen, show the existing preview, prompt `Type SEND to
  authorize:` and require exact `SEND`; then SMTP prompts/settings as CLI and
  `execute_email` sequentially. Cancel/anything else = no send. Limits and
  dedup come from existing `plan_requests`.
- **Profile**: fields name, email, city, postal_code, country, birth_year.
  Enter edits via a line prompt (built-in input), validates through `Profile`,
  saves with `save_profile`. No identity-number fields allowed.

## Architecture

- `privacy_reclaim/tui_keys.py`: key reader (`read_key`) for Unix termios and
  Windows msvcrt; `run_tui` tests inject a key function.
- `privacy_reclaim/tui_render.py`: pure line renderers for each screen.
- `privacy_reclaim/tui.py`: app state, navigation, profile/guide/email actions,
  `run_tui(...)` with injectable i/o (keys, write, input_fn, getpass_fn,
  open_fn, sleep_fn); restores terminal in finally.
- `privacy_reclaim/cli.py`: zero-args TTY branch calls `run_tui` instead of
  old `run_menu`; non-TTY/unsupported-flags behavior unchanged.
- Delete `privacy_reclaim/menu.py` and `tests/test_menu.py` (replaced).
- `README.md`: Quick start describes tabs and keys instead of `d N`.

## Safety rules

TUI never sends email without: explicit `s` → preview shown → typed exact
`SEND`; reuses `plan_requests` (dedup + daily cap + run limit), `preview`,
`execute_email`, SMTP settings/password prompt (getpass, never stored), TLS
rules. Manual done only changes local state. Tests use mocked SMTP; no real
network or browser; socket safety net remains.

## Verification

- New unit tests for key decoding (fake bytes), rendering, navigation, profile
  validation/save, guide done transitions, email checkbox toggle + SEND gate
  (no SMTP unless exact SEND), limits via existing planner.
- CLI zero-args test patched to new entry.
- Real pty smoke test: open tabs, toggle checkbox, mark manual done, quit;
  full suite `python -m unittest discover -s tests -v` green.
- README commands run with real output.

## Open calls (builder may settle)

Exact colors/padding, line truncation to terminal width, whether the Email
list shows services none selected, Windows ANSI enabling detail.
