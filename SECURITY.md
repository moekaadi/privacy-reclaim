# Security policy and threat model

`privacy-reclaim` handles personal data and (at send time) an SMTP password,
so it is built to fail closed and to store as little as possible.

## Assets

- User PII: name, email, optional city/postal code/country/birth year.
- SMTP credentials, including the transient password entered at send time.
- Request history, which reveals privacy-seeking behaviour.
- Integrity of outgoing requests (recipients come only from the registry).
- Registry integrity (verified endpoints, source URLs, verification dates).

## Threat model

| # | Threat | Mitigation |
|---|---|---|
| T1 | Other local users/malware read state | State lives outside the repo; directory `0700`, files `0600` where supported; SMTP password never stored |
| T2 | PII accidentally committed to Git | State outside repo; `.gitignore` excludes state/profile/logs; fictitious fixtures only; tests assert no real-looking identifiers in repo data |
| T3 | Email header injection via profile fields | `sanitize_header` rejects CR/LF/NUL and control characters; strict addr-spec validation; recipients only from the registry; CC/BCC rejected |
| T4 | SMTP MITM / downgrade | TLS mandatory with `ssl.create_default_context()` (certificate + hostname verification); only ports 465 (SSL) and 587 (STARTTLS); no plaintext path exists |
| T5 | Tool abused for spam/harassment | 5 emails per run, 5 per day, 60 s minimum interval, persisted; preview plus typed `SEND`; no bulk recipients; no auto follow-ups or retries |
| T6 | Duplicate requests to the same broker (aliases/shared endpoints) | Dedup on `(profile_id, endpoint, request type)`; never resend sent/uncertain/manual/confirmed requests |
| T7 | Crash/uncertain SMTP delivery leads to blind resend | `sending` state is committed before message data; recovery marks `delivery_uncertain`; manual `--resolve` only |
| T8 | Stale/dead/wrong endpoints | Verification dates and `verified` flag; `--list` shows freshness and `UNVERIFIED`; unverified email is never sent; `--status` shows history |
| T9 | Logs leak PII | Redacting logger; bodies/identifiers never logged by default; `redact()` applied to incidental strings |
| T10 | False success claims | `sent` is not removal; `removal_confirmed` only via explicit `--confirm` |
| T11 | Non-interactive misuse (scripts piping `--send`) | `--send` refuses when stdin is not a TTY (exit code 2) |
| T12 | Over-collection of identity data | Schema rejects personnummer/CPR/SSN/ID fields; strong-ID routes are guided-manual only |
| T13 | Prompt injection via web content (research/registry updates) | Web text is treated as data; CONTRIBUTING_BROKERS.md requires human verification of sources |

**Out of scope:** a compromised OS or keyloggers, broker-side non-compliance,
mailbox-provider security, and legal outcomes.

## TLS policy

Implemented in `privacy_reclaim/mailer.py`:

- **Port 465**: implicit TLS via `smtplib.SMTP_SSL` with
  `ssl.create_default_context()`.
- **Port 587**: plain connection followed by `STARTTLS` with
  `ssl.create_default_context()`. If the server does not advertise STARTTLS,
  the send fails closed with status `failed` (`starttls_unsupported`).
- Any other port is refused before connecting (`unsupported_port`). No
  plaintext authentication or delivery path exists.
- Socket timeout is 30 seconds.
- A definitive failure before message data (connect, auth, recipient refused)
  is recorded as `failed`. Anything ambiguous after data started (timeout,
  disconnect, unexpected SMTP error) is recorded as `delivery_uncertain` and
  is never retried automatically.
- Message construction rejects `Cc`/`Bcc`, invalid From/To addresses and
  control characters in the Subject before any SMTP object is created.

## Injection guards

- `sanitize_header()` rejects CR, LF, NUL and any control character.
- `validate_address()` accepts only a bare, strict `local@domain.tld`
  addr-spec: no display names, no multiple addresses, no surrounding
  whitespace, no control characters.
- Profile validation rejects control characters in free-text fields and
  rejects forbidden identity fields (`personnummer`, `cpr`, `ssn`,
  `social_security_number`, `id_document`) and unknown fields.
- Recipients are taken only from the registry; there is no arbitrary
  recipient input.

## State permissions

State is created outside the repository (`paths.py`): `~/.privacy-reclaim` on
Linux, `%LOCALAPPDATA%\privacy-reclaim` on Windows,
`~/Library/Application Support/privacy-reclaim` on macOS, or the directory in
`PRIVACY_RECLAIM_HOME`. The directory is created/forced to `0700` and the
profile, SQLite database and log file to `0600` where the OS supports POSIX
permissions.

## Credential handling

- The SMTP password is requested with `getpass.getpass()` at send time. It is
  never written to disk, never logged, and is redacted from error details if
  it appears in an exception message.
- Only `host`, `port` and `username` are read from `settings.json` (extra
  keys are ignored). There is no password field.
- Send failures record only the exception class name and SMTP code (for
  example `SMTPAuthenticationError (code 535)`), not the password.
- Never put credentials, app passwords or real personal data in bug reports,
  issues, test fixtures or commits.

## Logging

`privacy_reclaim/safelog.py` configures the `privacy_reclaim` logger to write
`<state-dir>/app.log` (mode `0600`). Every record passes through `redact()`,
which replaces the profile's name, email, city and postal code
(case-insensitively, longest values first) with `[REDACTED]`. Message bodies
and personal identifiers are not logged by default.

## Reporting a vulnerability

Please open a **GitHub issue** on the repository for security problems.
Include:

- the affected version/commit and operating system;
- reproduction steps using fictitious data only;
- the expected and observed behaviour.

Do **not** include real personal data, email addresses of real people,
passwords, app passwords, SMTP logs with credentials, or vulnerability
details about third-party services. If a report needs private context,
minimise it to the smallest reproducible description without secrets. We do
not operate any server or collect telemetry, so there is no central incident
response process beyond fixing the code in the repository.
