# privacy-reclaim

A free, local-only, privacy-first Python command-line tool that helps you
request removal of your personal data from a small set of **verified** data
brokers in Sweden, Denmark and the United States.

## What it is — and what it is not

**It is:**

- A local CLI over the Python standard library only (no third-party packages).
- A registry-driven tool: 25 verified services (15 SE, 5 DK, 5 US; EU reserved
  with an empty registry). Every entry carries source URLs and a verification
  date.
- Safe by default: a normal run only **previews** the requests it would make.
  CLI SMTP sending requires `--send`, an interactive terminal and typing
  `SEND`; TUI email handoff uses `s`, preview, and typing `OPEN` to open your
  default mail app (the tool itself sends nothing and asks for no credentials).
- A tracker: it keeps a local request history with duplicate prevention and
  persisted anti-spam limits.
- A guide for manual removals (BankID/MitID self-service, web forms, unverified
  email endpoints) — most removals are guided manual workflows.

**It is not:**

- A guarantee that data is removed, hidden or never reappears.
- A browsing/automation bot. It never bypasses CAPTCHA, BankID, MitID or
  identity checks, never submits ID documents, and never scrapes brokers.
- A legal service or legal advice. See [LEGAL.md](LEGAL.md).
- A cloud service. There is no account, telemetry or central database.

## Requirements and install

- Python 3.11 or newer. Standard library only; install nothing else.
- Supported operating systems: Linux, Windows and macOS.

No `pip install`, no virtual environment and no third-party dependency is
needed.

## Quick start

### Run directly from the link (no clone, no cd)

Paste one command into your terminal and the interactive TUI opens
(requires the `main` branch to be pushed):

Linux / macOS:

```sh
TMP=$(mktemp); curl -fsSL https://raw.githubusercontent.com/moekaadi/privacy-reclaim/main/run.py -o "$TMP" && python3 "$TMP"
```

Windows (PowerShell):

```powershell
curl.exe -fsSL https://raw.githubusercontent.com/moekaadi/privacy-reclaim/main/run.py -o run.py; python run.py
```

Windows (cmd):

```bat
curl.exe -fsSL https://raw.githubusercontent.com/moekaadi/privacy-reclaim/main/run.py -o run.py && python run.py
```

Note for Windows: avoid `python -c "…urlopen…exec…"` one-liners — antivirus
software flags in-memory download-and-execute as malware. Saving `run.py` and
running it as a normal script avoids that.

`run.py` downloads the repository to `~/.cache/privacy-reclaim` over HTTPS,
extracts it safely and opens the interactive TUI. The first time, create your profile
through the same link (add `--init`):

Linux / macOS:

```sh
TMP=$(mktemp); curl -fsSL https://raw.githubusercontent.com/moekaadi/privacy-reclaim/main/run.py -o "$TMP" && python3 "$TMP" --init
```

Windows (PowerShell):

```powershell
curl.exe -fsSL https://raw.githubusercontent.com/moekaadi/privacy-reclaim/main/run.py -o run.py; python run.py --init
```

Windows (cmd):

```bat
curl.exe -fsSL https://raw.githubusercontent.com/moekaadi/privacy-reclaim/main/run.py -o run.py && python run.py --init
```

Trust note: these commands save a small script (`run.py`) and run it; it
executes the repository's code fetched over HTTPS, so inspect `run.py` first.

### Or clone and run from the repository root

```sh
git clone https://github.com/moekaadi/privacy-reclaim
cd privacy-reclaim
python privacy_reclaim.py
```

Run with no arguments in a terminal to open the interactive TUI with tabs
Home, Sweden, Email and Profile. Arrow keys or Tab move between tabs and
rows, Enter opens the manual guide (or edits a profile field), Space toggles
email selection, `m` marks a manual service done, `s` previews selected
email requests and requires typing `OPEN` exactly to hand them to your
default mail app via `mailto:`, and `q` quits. The TUI does not ask for
SMTP credentials or send mail itself; SMTP is CLI-only (see
[Sending email](#sending-email-opt-in) below).

1. Create your local profile (interactive; it asks for your name and email and
   optional city/postal code/country/birth year):

```sh
python privacy_reclaim.py --init
```

2. Preview requests for a country (dry-run is the default for request
   commands — no emails are sent):

```sh
python privacy_reclaim.py --se
```

3. Review the preview. If you want to send the email requests, opt in
   explicitly (see [Sending email](#sending-email-opt-in) below).

Typical commands from the specification:

```sh
python privacy_reclaim.py --se
python privacy_reclaim.py --dk --language da
python privacy_reclaim.py --se --dk --us
python privacy_reclaim.py --all --dry-run
python privacy_reclaim.py --status
```

`--list` shows every registered service with its methods, verification date
and status (including `UNVERIFIED` email endpoints and `INACTIVE` services):

```sh
python privacy_reclaim.py --list
```

### All flags

| Flag | Meaning |
|---|---|
| `--se` | Select Swedish services |
| `--dk` | Select Danish services (Denmark; `DE` is reserved for Germany and is not accepted) |
| `--us` | Select US services |
| `--eu` | Select EU services (planned, registry is empty in the MVP) |
| `--all` | Select all countries (SE+DK+US+EU) |
| `--list` | List available services |
| `--status` | Show request history |
| `--init` | Create or update the local profile (interactive terminal required) |
| `--dry-run` | Preview only, no sending. Default when `--send` is absent. Always wins over `--send` |
| `--send` | Actually send email requests (requires a TTY and typing `SEND` exactly) |
| `--limit N` | Maximum emails this run; `N` must be 1–5 (can only lower the cap, never raise it). Default 5 |
| `--language sv\|da\|en\|auto` | Language override (default `auto`: the service's default language) |
| `--confirm SERVICE_ID` | Mark removal confirmed for a service's `sent`/`manual_done` requests |
| `--complete-manual SERVICE_ID` | Mark `manual_required` request(s) as completed |
| `--resolve SERVICE_ID sent\|failed` | Resolve an uncertain delivery after you check your outbox/bounces |

`--status`, `--list`, `--confirm`, `--complete-manual` and `--resolve` do not
require a country flag. A country flag is required for preview and send runs.

### Exit codes

| Code | Meaning |
|---|---|
| `0` | Success (including preview, list, and a cancelled send) |
| `1` | Runtime error: no profile, no history, registry problem, a status command with no matching rows, or a send run in which at least one request definitively failed |
| `2` | Usage or safety refusal: bad arguments, `--limit` outside 1–5, no country selected, non-TTY `--init`/`--send`, invalid `--resolve` outcome |

## Sending email (opt-in)

There are two opt-in paths: the TUI hands each selected request to your
default mail app with a `mailto:` link (press Send there), while the CLI
`--send` path below sends directly over SMTP. SMTP, `settings.json` and the
SMTP password prompt are CLI-only; the TUI never uses SMTP.

Preview is always the default. To actually send from the CLI:

1. Make sure an SMTP account is ready. The mailer accepts **only port 465
   (implicit TLS/SSL) or port 587 (STARTTLS)**, always with mandatory
   certificate and hostname validation (`ssl.create_default_context()`). There
   is no plaintext fallback and no other port is accepted.
2. Prefer an app-specific password if your mail provider supports it (for
   example Gmail or Outlook app passwords). Never use your main account
   password where an app password is available.
3. Optional: create `<state-dir>/settings.json` (see
   [State location](#state-location)) containing `host`, `port` and
   `username` only, for example:

   ```json
   {"host": "smtp.example.com", "port": 587, "username": "anna.exempelsson@example.com"}
   ```

   If the file is missing, the CLI prompts for host, port (default 587) and
   username. The SMTP **password is never stored**: it is requested with
   `getpass` at send time and never logged or written to disk.
4. Run with `--send` in an interactive terminal:

   ```sh
   python privacy_reclaim.py --se --send
   ```

   The preview is shown first, then you must type `SEND` exactly to authorize
   sending. Anything else cancels without sending. `--send` refuses to run
   when stdin is not a TTY (exit code 2), and `--dry-run` always beats
   `--send`.

Only email endpoints marked `verified: true` in the registry are ever
planned for sending. Recipients come only from the registry (no CC/BCC, no
arbitrary recipient lists, no automatic retries or follow-ups). Sending is
sequential.

### Limits and duplicate prevention

- Maximum **5 emails per run** and **5 emails per day**. A minimum of
  **60 seconds between sends** applies to CLI SMTP sends; TUI `mailto:`
  opens local compose windows. Limits are persisted in the local state
  database and survive restarts. `--limit N` may lower the per-run cap
  (1–5); values above 5 are rejected with exit code 2.
- Duplicate requests are prevented per `(profile, endpoint, request type)`.
  Aliases and shared endpoints therefore do not get duplicate email (for
  example Krak and De Gule Sider share one email endpoint). A request already
  `sent`, `delivery_uncertain`, `manual_done` or `removal_confirmed` is never
  resent.
- **Dry-run writes no request or send-log rows** and never opens an SMTP
  connection.
- Request states: `pending`, `sending`, `sent`, `delivery_uncertain`,
  `failed`, `manual_required`, `manual_done`, `removal_confirmed`.
- A crash or ambiguous SMTP error after message data started is recorded as
  `delivery_uncertain` and is **never** resent automatically. Check your
  outbox/bounces and resolve it explicitly:

  ```sh
  python privacy_reclaim.py --resolve se-ratsit sent
  # or
  python privacy_reclaim.py --resolve se-ratsit failed
  ```

- After you complete a guided manual action (BankID, MitID, form, etc.), record
  it locally, then mark removal confirmed when the service confirms:

  ```sh
  python privacy_reclaim.py --complete-manual se-hitta
  python privacy_reclaim.py --confirm se-hitta
  ```

For CLI SMTP sends, `sent` only means your SMTP server accepted the message.
For TUI `mailto:` handoff it only means the URL was opened in your mail app.
Neither means the broker received or read the message, and neither means
removal happened.
`removal_confirmed` is only set by your explicit `--confirm`.

## State location and permissions

All state lives **outside the git repository**, in a directory created with
restrictive permissions where the OS supports it (directory `0700`; files
`0600`).

| OS | Default state directory |
|---|---|
| Linux | `~/.privacy-reclaim` |
| Windows | `%LOCALAPPDATA%\privacy-reclaim` |
| macOS | `~/Library/Application Support/privacy-reclaim` |

Override with the `PRIVACY_RECLAIM_HOME` environment variable. The directory
contains:

- `profile.json` — your minimal profile (name, email, optional city, postal
  code, country, birth year). No personnummer/CPR/SSN/ID-document fields are
  accepted.
- `state.db` — SQLite request history, delivery states, dedup and send-log
  limits.
- `app.log` — redacted log file.
- `settings.json` — optional SMTP host/port/username (never the password).

## Supported services and legal notes

See [SUPPORTED_SERVICES.md](SUPPORTED_SERVICES.md) for the registered
services, re-verification dates and limitations, and [LEGAL.md](LEGAL.md) for
the legal framework and source URLs. Services with a self-service route
(BankID/MitID) are always manual, even when an email is also published.
Email handoff is available only for verified email routes without a
self-service route; the rest are guided manual workflows. Additional Swedish
entries are documented in `research/06-sweden-additional-brokers.md`. Unverified
email addresses (Krak/De Gule Sider `Privacy@krak.dk`, Paqle
`gdpr@paqle.com`) are manual-only until re-verified and are never sent to.

## Limitations

- Removal is not guaranteed. Many services only suppress or hide a listing,
  and data can reappear from public records (SPAR, CVR, US public records).
- Swedish certificate holders: GDPR applicability is contested and
  case-by-case after CJEU C-199/24; IMY's November 2026 decisions are
  appealable and not final (appeal status unconfirmed as of 2027-01-01).
  Templates request; they do not demand.
- US opt-outs are mostly voluntary; statutory deletion rights depend on state,
  thresholds and exceptions.
- The CLI cannot complete BankID/MitID/CAPTCHA/email-confirmation steps; those
  are guided manual actions.
- SMTP `sent` means accepted by your SMTP server only — not delivery, not
  read, not compliance.
- Registry data ages. Verification dates are shown; re-verification is a
  contribution workflow (see [CONTRIBUTING_BROKERS.md](CONTRIBUTING_BROKERS.md)).
- Nothing here is legal advice.

## Development and testing

Run the full test suite (no network, SMTP mocked):

```sh
python -m unittest discover -s tests -v
```

Run the demo dry-run (preview only; requires a profile from `--init`):

```sh
python privacy_reclaim.py --all --dry-run
```

All examples and fixtures use clearly fictitious data such as
`Anna Exempelsson` / `anna.exempelsson@example.com`. Never put real personal
data in issues, tests or fixtures. See [CONTRIBUTING.md](CONTRIBUTING.md) and
[CONTRIBUTING_BROKERS.md](CONTRIBUTING_BROKERS.md).

## Project documents

- [SECURITY.md](SECURITY.md) — threat model, TLS policy, state permissions, reporting
- [PRIVACY.md](PRIVACY.md) — what is stored locally and what is never collected
- [LEGAL.md](LEGAL.md) — legal framework, verified facts vs interpretation
- [SUPPORTED_SERVICES.md](SUPPORTED_SERVICES.md) — registered services and limitations
- [CONTRIBUTING.md](CONTRIBUTING.md) — development workflow
- [CONTRIBUTING_BROKERS.md](CONTRIBUTING_BROKERS.md) — adding and re-verifying brokers
- [LICENSE](LICENSE) — MIT

## Simulator (try it safely)

Run the TUI safely with a fictitious profile (`Anna Exempelsson` /
`anna.exempelsson@example.com`), a temporary state directory that is removed
on exit, and simulated opens (`SIMULATED: would open <url>`). No real profile,
state directory, network, email, browser or mail app is used.

Linux/macOS one-liner:

```sh
TMP=$(mktemp); curl -fsSL https://raw.githubusercontent.com/moekaadi/privacy-reclaim/main/run.py -o "$TMP" && python3 "$TMP" --demo
```

Windows PowerShell:

```powershell
curl.exe -fsSL https://raw.githubusercontent.com/moekaadi/privacy-reclaim/main/run.py -o run.py; python run.py --demo
```

Windows cmd:

```bat
curl.exe -fsSL https://raw.githubusercontent.com/moekaadi/privacy-reclaim/main/run.py -o run.py && python run.py --demo
```

From a cloned repository:

```sh
python privacy_reclaim.py --demo
```

`--demo` requires an interactive terminal. It never touches
`~/.privacy-reclaim` and sends no real emails.
