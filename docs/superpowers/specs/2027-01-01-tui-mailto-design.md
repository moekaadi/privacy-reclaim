# Design: TUI email via mailto (default mail app)

Date: 2027-01-01 · Approved in chat

## Intent

Replace TUI SMTP sending with handing selected messages to the user's default
mail application via `mailto:`. No credentials, no OAuth, no inbox access, no
reply tracking. SMTP stays CLI-only for technical users.

## Behavior

- Email tab: Space toggles checked services; `s` shows the preview of checked
  services and asks to type `OPEN`. Anything else cancels (no mail app opens,
  no DB rows).
- On `OPEN`: for each checked service, build subject/body with the existing
  templates, encode into a `mailto:` URL (single recipient = registry endpoint
  only), open it with the OS default mail handler, mark that service `sent`
  and record the send (same 5/run, 5/day, 60s? mailto is local; limits apply
  from shared planner/logic), and show "Opened N message(s) — press Send in
  your mail app".
- Only registry endpoints are ever placed in To; never any other recipient.
- No SMTP settings UI in TUI; `privacy_reclaim/cli.py --send` keeps existing
  SMTP behavior/settings.json/getpass untouched.
- Duplicate protection/history: state `sent` blocks re-selection through
  `plan_requests` and the daily cap counts opened messages.

## Limits/notes

- `mailto:` body length may be truncated by some mail clients on very long
  templates; short templates fit. If opening fails, print a clean message and
  leave state untouched.
- No tracking, no reply detection, no automatic follow-up.

## Files

- Modify `privacy_reclaim/tui.py` (remove SMTP/getpass/execute flow; add
  `open_mailto(url)` platform opener; `_open_mailto_selected`), README TUI and
  sending notes.
- Replace TUI SMTP tests with mailto behavior tests; keep CLI SMTP tests.
