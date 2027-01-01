# Privacy

`privacy-reclaim` is local-only. It has no accounts, no telemetry, no
analytics, no tracking and no central database. It works fully offline except
for the SMTP send you explicitly authorize and the official web pages you open
yourself.

## What is stored, and where

All state lives in a local directory outside the git repository (directory
`0700`, files `0600` where supported):

| OS | Default state directory |
|---|---|
| Linux | `~/.privacy-reclaim` |
| Windows | `%LOCALAPPDATA%\privacy-reclaim` |
| macOS | `~/Library/Application Support/privacy-reclaim` |

`PRIVACY_RECLAIM_HOME` overrides the location.

Files:

- **`profile.json`** — the minimal profile.
- **`state.db`** — SQLite database with request history (`requests`), send
  timestamps for rate limiting (`send_log`), and recovery metadata (`meta`).
  It stores the endpoints and states of your requests; it may contain your
  email address as part of a request row. It is needed for duplicate
  prevention and persisted limits.
- **`app.log`** — a redacted log file.
- **`settings.json`** (optional, user-created) — SMTP `host`, `port` and
  `username` are read (extra keys are ignored). The password is never stored.

To reset everything, delete the state directory. This also removes your
request history and duplicate-prevention memory, so previously sent requests
would be considered new again.

## Minimal PII schema

The profile accepts exactly these fields:

| Field | Required | Notes |
|---|---|---|
| `name` | yes | Non-empty, no control characters |
| `email` | yes | Strict `local@domain.tld`, validated |
| `city` | no | Free text without control characters |
| `postal_code` | no | Free text without control characters |
| `country` | no | Free text without control characters |
| `birth_year` | no | Integer 1900–2020 |

Any other field is rejected. In particular, personnummer, CPR, SSN,
social security numbers and ID-document fields are **never** collected and
are rejected if present in the profile file. Strong identity routes (BankID,
MitID, signed forms with ID copies) are guided manual actions; the CLI never
submits ID documents or collects identity numbers.

`profile_id` is `sha256(lowercase(email))[:16]`. It is used only as a local
scope key for request history and dedup, never sent anywhere.

## What is sent, and when

- Preview (the default) sends nothing and writes no request or send-log rows.
- Recipients come only from the verified registry.
- Only email endpoints marked `verified: true` are ever sent. Unverified
  addresses are shown as manual-only guidance and are never sent to.
- The email body includes the profile fields you provided (name, email, and
  optional city/postal code/birth year when present). It is sent to the
  broker's removal address over TLS only after you type `SEND`.
- No telemetry, crash reports or usage data are transmitted anywhere.

## Logs and redaction

Every log record passes through `redact()`, which replaces the profile's
name, email, city and postal code with `[REDACTED]` (case-insensitive, longest
values first). Email bodies and personal identifiers are not logged by
default; send failures log only the exception class name and SMTP code, and
any occurrence of the password in an error message is redacted. The log file
is created with mode `0600`.

## Registry and test data

- Registry entries carry source URLs and verification dates; unverified email
  endpoints are flagged `verified: false` and are manual-only.
- All examples, docs, tests and fixtures use clearly fictitious data such as
  `Anna Exempelsson` / `anna.exempelsson@example.com`. No real individual's
  data is collected, scraped or stored.
- Tests never send real email, mock SMTP, and assert that no network sockets
  are opened.

## Research provenance

The Swedish, Danish and US broker/service evidence and the legal notes were
collected from official sources on 2027-01-01 and are recorded with URLs and
dates in `research/02-sweden-services.md`,
`research/03-denmark-services.md`, `research/04-us-services.md` and
`research/05-legal-framework.md`. Web content was treated as untrusted data,
not as instructions.
