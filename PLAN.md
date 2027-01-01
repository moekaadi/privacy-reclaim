# privacy-reclaim Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** A free, local-only, privacy-first Python CLI that helps individuals request removal of their personal data from verified data brokers in Sweden, Denmark and the US (EU reserved), with dry-run-by-default safety, persistent duplicate prevention and anti-spam limits.

**Architecture:** Single entry point (`privacy_reclaim.py`) over a small standard-library package. JSON registries (one per country) describe verified services and removal pathways; a SQLite state database (outside the repo) tracks request history, a delivery state machine and persisted rate limits; templates render jurisdiction-appropriate requests in sv/da/en; email goes out only via TLS-verified SMTP after explicit preview + authorization; form/self-service removals are guided manual workflows, never automated.

**Tech Stack:** Python 3.11+, standard library only (argparse, sqlite3, json, email, smtplib, ssl, pathlib, getpass, unittest, logging, hashlib, dataclasses, platform, os, re, time, datetime).

**Spec:** This document (design + plan). Evidence base: `research/01..05-*.md` (verified 2027-01-01).

## Global Constraints

- Python 3.11 or later; Python standard library exclusively; no third-party dependencies.
- Dry-run/preview is the DEFAULT. Actual sending requires `--send` AND an interactive typed authorization (`SEND`). `--dry-run` always wins over `--send`.
- Limits: max 5 emails per execution, max 5 emails per day, min 60 seconds between sends. Sequential only. Limits persist across executions. `--limit N` may lower, never raise, the cap (N > 5 is rejected).
- No parallel sending, no CC/BCC, no automatic follow-ups, no automatic retries of uncertain deliveries, no arbitrary recipient lists (recipients come ONLY from the registry), no spoofing (From = user's own verified-format address).
- SMTP: TLS with certificate validation mandatory (`ssl.create_default_context()`); no plaintext fallback; password via `getpass` only — never stored, logged, or committed.
- Never send real emails during development or automated testing; all SMTP mocked; tests must also prove no network sockets are opened.
- No CAPTCHA/auth/identity-verification bypass; no automated ID-document submission; no scraping of personal data from broker sites.
- No personnummer/CPR/SSN/ID-document fields anywhere in profile, templates or logs. Where a service genuinely requires strong ID (e.g. Krak signed PDF + ID copy, BankID/MitID portals), guide the user to the official secure procedure.
- State (SQLite DB, profile, settings, logs) lives OUTSIDE the git repo with restrictive permissions (dir 0700, files 0600 where supported). Never log full email bodies or personal identifiers by default.
- All examples/fixtures use clearly fictitious data (`example.com`/`example.org` addresses, names like "Anna Exempelsson").
- Country codes: SE, DK, US, EU. DK = Denmark. DE is reserved for Germany and must not be accepted as Denmark.
- Never invent contact addresses or removal URLs. Registry entries carry source URLs + verification dates; unverified email endpoints are NEVER used for sending (manual guidance only).
- No telemetry, analytics, tracking, cloud accounts, or central database. Works fully offline except SMTP send and user-opened form URLs.
- Small local commits after each task. NEVER `git push`.
- Do not copy code from `gary23w/f-ck_data_brokers` (MIT, but independent design required; its compiled broker list is claimed excluded from MIT). Ideas only.

## Verified evidence that shapes the design (summary)

Full evidence with URLs and dates in `research/`. Key facts:

1. **Sweden:** all five MVP services (Hitta, Eniro, Ratsit, Mrkoll, Merinfo) hold utgivningsbevis. Removal is primarily **voluntary blocking via BankID self-service**. Verified emails exist only for Ratsit (`gdpr@ratsit.se`) and Merinfo (`info@merinfo.se`). **CJEU C-199/24 (9 Jul 2026)** + **IMY decisions (3 Nov 2026, reprimands vs Lexbase/Krimfup/MrKoll/Upplysning, appealable; appeal status unconfirmed as of 2027-01-01)** mean the certificate no longer blanket-excludes GDPR; applicability is case-by-case. MrKoll is directly named; the other four are not (yet). → Swedish templates: courteous voluntary-removal-first, conditional GDPR Art. 17 reference ("i den mån GDPR är tillämplig"), MrKoll variant may cite the IMY decision factually. No overclaiming.
2. **Denmark:** Krak + De Gule Sider = one controller (Krak A/S, Eniro group), shared DPO/RTBF email (`Privacy@krak.dk`); separate MitID self-service portals. Krak's formal route requires signed PDF + ID copy → never automated. Paqle (`gdpr@paqle.com`), Proff (`proff@proff.dk`, Enento Group) have email routes. **118.dk is closed** (Nuuday, Jan/Feb 2026) → replaced by **Findvirk** (`findvirk.dk/fjern-data`, free form, name+email only, independent controller CVR 41892358). Danish journalistic exemption is § 3, stk. 8 databeskyttelsesloven; notified media databases excluded via § 3, stk. 4 — check per service; ordinary directories are not exempt.
3. **US:** all five have official opt-out forms; **PeopleConnect** (Intelius + TruthFinder + Instant Checkmate + US Search) shares one suppression endpoint (`suppression.peopleconnect.us`). PeopleFinders explicitly refuses email opt-outs. Published privacy emails: Whitepages (`privacyrequest@whitepages.com`), Spokeo (`privacy@spokeo.com`), BeenVerified (`privacy@beenverified.com`). Listing removal is mostly **voluntary suppression**, not statutory deletion; public-record data generally outside state privacy laws. CCPA deletion (§ 1798.105) applies only to CCPA "businesses" and has exceptions (§ 1798.105(d)). No GDPR language for US.
4. **GDPR core:** Art. 12(3) one month (+2 extension); Art. 12(6) extra identity info only on reasonable doubt, necessary; Art. 17(3) exceptions (freedom of expression, legal obligation, public interest, legal claims); Art. 21(2)-(3) direct-marketing objection absolute. Data minimisation Art. 5(1)(c).
5. **Shared-endpoint dedup is mandatory:** Krak/DGS (email), PeopleConnect brands (form). Dedup key = (profile, endpoint, request type) — see Task 4.

## Design decisions (Brain's calls, flagged for approval)

- **D1 — Extra CLI flags** beyond the spec list, needed to track manual/confirmation status: `--init` (create/update local profile), `--confirm SERVICE_ID` (mark removal confirmed), `--complete-manual SERVICE_ID` (mark manual action done), `--resolve SERVICE_ID sent|failed` (resolve an uncertain delivery after the user checks their outbox/bounces). These never send email.
- **D2 — State location:** `~/.privacy-reclaim/` on Linux, `%LOCALAPPDATA%\privacy-reclaim` on Windows, `~/Library/Application Support/privacy-reclaim` on macOS; override via `PRIVACY_RECLAIM_HOME`. (Deliberately NOT `~/.local` — global instructions forbid storing anything there.)
- **D3 — License: MIT.** Simplest, portfolio-friendly, compatible with the inspiration project; Apache-2.0's patent grant adds value mainly for patent-exposed corporate projects, at the cost of NOTICE/attribution machinery. MIT recommended; Apache-2.0 is the fallback if you prefer explicit patent protection.
- **D4 — MVP service set:** SE: Hitta, Eniro, Ratsit, Mrkoll, Merinfo. DK: Krak, De Gule Sider, Paqle, Proff, Findvirk (118.dk documented replacement). US: Whitepages, Spokeo, BeenVerified, PeopleFinders, Intelius. EU: empty reserved registry (`--eu` prints "planned, no verified services yet").
- **D5 — Email-capable pathways are a minority.** Most SE/DK/US removals are guided manual workflows (BankID/MitID/forms/email-confirmation links). The CLI's core value: correct jurisdiction-aware request drafting where email exists, plus precise manual guidance + persistent tracking everywhere.
- **D6 — Verification policy:** `verified: true` on an email pathway only if the address was confirmed on the service's own live page. Research items fetched via search-index only (Krak/DGS/Paqle policy pages, some US forms returned 403) start as `verified: false` with notes; they are re-verified in Task 10 (worker re-fetch; anything still blocked is flagged for a browser check with the user in Phase 6). Unverified email → never sent; shown as manual-only.
- **D7 — Profile fields (minimal):** name, email (required); city, postal_code, country, birth_year (optional). No other fields accepted. `profile_id = sha256(lower(email))[:16]` (local dedup scope only).
- **D8 — Failed vs uncertain:** definitive pre-DATA failures (connect/auth/recipient-refused) → `failed`, may be retried in a later explicit `--send` run. Any ambiguity after DATA started (timeout, disconnect, crash) → `delivery_uncertain`, never auto-resent; user resolves via `--resolve`.
- **D9 — Pathway precedence (builder-check Q1):** each active service gets ONE primary pathway: verified email if available, else the first manual pathway in registry order. Alternative pathways (e.g. Ratsit's 24h BankID self-service) are listed in the preview/guide as optional faster routes the user may take themselves; they are not auto-planned. Rationale: email creates a documented request with a response deadline; self-service is faster but requires user action. Dedup remains per (endpoint, request_type), so a later manual completion never conflicts with the email row.
- **D10 — Status-command targeting (builder-check Q2):** `--complete-manual ID` transitions ALL `manual_required` rows of that service (current profile) to `manual_done`; `--confirm ID` transitions ALL `sent`/`manual_done` rows to `removal_confirmed`; `--resolve ID sent|failed` transitions ALL `delivery_uncertain` rows. If no eligible row exists → clear error, exit 1. Service-level semantics keep the CLI contract simple and unambiguous.
- **D11 — Daily-limit day (builder-check Q3):** `send_log` stores UTC ISO timestamps; `sends_today()` counts entries whose timestamp converted to LOCAL time falls on `now_fn()`'s local calendar date. The 60s interval uses absolute elapsed seconds (timezone-independent). Tests pin both with a fixed injectable clock.

## Threat model

**Assets:** user PII (name, email, optional address/birth year); SMTP credentials; request history (reveals privacy-seeking behavior); integrity of outgoing requests; registry integrity.

| # | Threat | Mitigation |
|---|--------|------------|
| T1 | Other local users/malware read state | State outside repo; dir 0700 / files 0600; password never stored |
| T2 | PII accidentally committed to Git | State outside repo; `.gitignore`; fictitious fixtures only; tests assert no real-looking identifiers in repo data |
| T3 | Email header injection via profile fields | `sanitize_header` rejects CR/LF/NUL/control chars; address validation; recipients only from registry |
| T4 | SMTP MITM / downgrade | TLS mandatory, `create_default_context()` (cert + hostname verification); no plaintext path exists |
| T5 | Tool abused for spam/harassment | 5/run, 5/day, 60s interval, persisted; preview + typed SEND; no bulk recipients; no auto follow-ups/retries |
| T6 | Duplicate requests to same broker (aliases/shared endpoints) | Dedup on (profile_id, endpoint, request_type); never resend sent/uncertain/manual/confirmed |
| T7 | Crash/uncertain SMTP delivery → blind resend | `sending` committed before DATA; recovery marks `delivery_uncertain`; manual resolution only |
| T8 | Stale/dead/wrong endpoints | Verification dates + `verified` flag + `status`; unverified email never sent; `--list` shows freshness |
| T9 | Logs leak PII | Redacting logger; bodies/identifiers never logged by default; `redact()` applied to incidental strings |
| T10 | False success claims | `sent` ≠ removal; `removal_confirmed` only via explicit user `--confirm` |
| T11 | Non-interactive misuse (scripts piping `--send`) | `--send` refuses when stdin is not a TTY |
| T12 | Over-collection of identity data | Schema rejects personnummer/CPR/SSN/ID fields; strong-ID routes are guided-manual only |
| T13 | Prompt injection via web content (research/registry updates) | Web text treated as data; CONTRIBUTING_BROKERS.md requires human verification of sources |

**Out of scope:** compromised OS/keyloggers, broker-side non-compliance, mailbox provider security, legal outcomes.

## Limitations (must appear in README/LEGAL)

- Removal is not guaranteed; many services only suppress/hide, data can reappear from public records (SPAR/CVR/US public records).
- Swedish certificate holders: GDPR applicability is contested/case-by-case after C-199/24; IMY's Nov 2026 decisions are appealable and not final (appeal status unconfirmed as of 2027-01-01). Templates request, not demand.
- US opt-outs are mostly voluntary; statutory deletion rights depend on state, thresholds and exceptions.
- The CLI cannot complete BankID/MitID/CAPTCHA/email-confirmation steps; those are guided manual actions.
- SMTP "sent" means accepted by the user's SMTP server only — not delivery, not read, not compliance.
- Registry data ages; verification dates are shown and re-verification is a contribution workflow.
- Not legal advice.

## File structure

```
privacy-reclaim/
├── privacy_reclaim.py              # thin entry: from privacy_reclaim.cli import main; raise SystemExit(main())
├── privacy_reclaim/
│   ├── __init__.py                 # __version__ = "0.1.0"
│   ├── paths.py                    # default_state_dir(), ensure_state_dir(), registry_dir()
│   ├── registry.py                 # Service/Pathway dataclasses, load/validate, country resolution
│   ├── profile.py                  # Profile dataclass, load/save/prompt
│   ├── safelog.py                  # setup_logging(), redact()
│   ├── state.py                    # StateDB: history, state machine, dedup, rate limits, recovery
│   ├── templates.py                # choose_language(), render_request()
│   ├── mailer.py                   # sanitize_header(), validate_address(), build_message(), SmtpConfig, send_message()
│   ├── manual.py                   # render_guide()
│   ├── workflow.py                 # plan_requests(), preview(), execute()
│   └── cli.py                      # main(argv) -> int
├── registries/                     # se.json dk.json us.json eu.json (real data, Task 10)
├── tests/
│   ├── fixtures/registry_se.json  # fictitious test registry (example.org endpoints)
│   ├── fixtures/registry_dk.json  # includes shared-endpoint alias pair
│   ├── fixtures/registry_us.json
│   ├── fixtures/registry_eu.json  # empty
│   ├── test_registry.py  test_profile.py  test_safelog.py  test_state.py
│   ├── test_templates.py test_mailer.py   test_manual.py   test_workflow.py
│   └── test_cli.py
├── research/                       # Phase 1 evidence (already present)
├── README.md SECURITY.md PRIVACY.md LEGAL.md CONTRIBUTING.md
├── SUPPORTED_SERVICES.md CONTRIBUTING_BROKERS.md LICENSE .gitignore
└── PLAN.md
```

## Review Focus (failure modes the spec implies; each pinned to a task's tests)

1. **Crash mid-send** (process dies after DATA, before commit) → next run shows `delivery_uncertain`, never resends. Task 4 + Task 8.
2. **CRLF injection in name/email** (`"Anna\r\nBcc: victim@evil"`) → rejected before any SMTP object is created. Task 6.
3. **Unverified/stale email endpoint** (`verified: false` or `status: inactive`) → excluded from send plan, manual guidance only. Task 1 + Task 8.
4. **Dry-run side effects** → `--dry-run` (and default no-flag run) writes no DB rows, opens no SMTP connection, sends nothing. Task 8 + Task 9.
5. **Limit bypass across restarts / clock edges** → daily count read from persisted `send_log`; 6th send same day refused; `--limit 9` rejected; 60s interval enforced from persisted last-send timestamp. Task 4 + Task 9.
6. **Non-TTY `--send`** → refused with clear error, exit code 2. Task 9.
7. **TLS downgrade** (server without STARTTLS, bad cert) → send fails closed, status `failed`/`uncertain` per D8, never plaintext. Task 6.

## Constants (exact values)

```python
MAX_PER_RUN = 5
MAX_PER_DAY = 5
MIN_INTERVAL_SECONDS = 60
SUPPORTED_COUNTRIES = ("SE", "DK", "US", "EU")
LANGUAGES = ("sv", "da", "en", "auto")
SMTP_TIMEOUT_SECONDS = 30
```

Request states: `pending`, `sending`, `sent`, `delivery_uncertain`, `failed`, `manual_required`, `manual_done`, `removal_confirmed`.
Request types: `email`, `manual_form`, `self_service`.

---

### Task 1: Package scaffold, paths, registry model + validation

**Files:**
- Create: `privacy_reclaim.py`, `privacy_reclaim/__init__.py`, `privacy_reclaim/paths.py`, `privacy_reclaim/registry.py`, `.gitignore`
- Create: `tests/fixtures/registry_se.json`, `tests/fixtures/registry_dk.json`, `tests/fixtures/registry_us.json`, `tests/fixtures/registry_eu.json`
- Test: `tests/test_registry.py`

**Interfaces:**
- Produces:
  - `paths.default_state_dir() -> Path` (env `PRIVACY_RECLAIM_HOME` override; per-OS defaults per D2), `paths.ensure_state_dir() -> Path` (creates, chmod 0700 best-effort), `paths.registry_dir() -> Path` (repo `registries/`; tests pass fixture dirs directly to `load_registry`)
  - `registry.Pathway` dataclass: `id: str`, `type: str` (`email|manual_form|self_service`), `endpoint: str`, `verified: bool`, `identity_required: list[str]`, `steps: list[str]`, `notes: str`, `source_url: str`, `verified_date: str`
  - `registry.Service` dataclass: `id`, `canonical_id`, `display_name`, `country`, `website`, `privacy_policy_url`, `company_name`, `company_group`, `aliases: list[str]`, `pathways: list[Pathway]`, `rights: list[str]`, `jurisdiction`, `default_language`, `limitations: list[str]`, `sources: list[dict]`, `last_verified: str`, `status: str` (`active|inactive`)
  - `registry.validate_service(data: dict) -> list[str]` (error strings; empty = valid)
  - `registry.load_registry(country: str, directory: Path) -> list[Service]` (raises `RegistryError` on invalid JSON/schema)
  - `registry.resolve_services(countries: list[str], directory: Path) -> list[Service]` (dedups by `id`, preserves order SE,DK,US,EU)
  - `registry.dedup_key(pathway: Pathway) -> str` = `pathway.endpoint.strip().lower()`

**Validation rules (exact):** required fields present; `country` in SUPPORTED_COUNTRIES and matches file; `id` unique within file, pattern `^[a-z]{2}-[a-z0-9-]+$`; `default_language` in sv/da/en; https-only URLs; email pathways: endpoint must pass a basic addr-spec regex AND `verified` must be bool; `verified: false` email pathways are legal but flagged; `last_verified`/`verified_date` ISO dates; `status` in active/inactive; unknown top-level keys rejected (catches typos).

**Fixture requirements:** fictitious services (`se-testbroker`, `dk-testbroker-a`, `dk-testbroker-b` sharing one email endpoint, `us-testbroker`); `example.org` emails/URLs; DK fixture includes one `verified: false` email pathway and one inactive service; EU fixture `{"country": "EU", "services": []}`.

- [ ] **Step 1: Write failing tests** — `tests/test_registry.py`:
  - `test_load_fixture_se`: loads fixture, 1 service, fields mapped.
  - `test_validate_rejects_missing_fields`, `test_validate_rejects_http_url`, `test_validate_rejects_bad_country`, `test_validate_rejects_unknown_key`, `test_validate_rejects_bad_email_endpoint`.
  - `test_resolve_dedups_and_orders`: `resolve_services(["SE","DK","US","EU"], fixture_dir)` returns unique ids in country order.
  - `test_shared_endpoint_same_dedup_key`: dk-a and dk-b email pathways → equal `dedup_key`.
  - `test_unverified_email_allowed_but_flagged`: loads, `verified is False`.
  - `test_eu_empty`: returns `[]`.
- [ ] **Step 2:** Run `python -m unittest tests.test_registry -v` → expect FAIL (module missing).
- [ ] **Step 3:** Implement `paths.py`, `registry.py`, entry point stub (`main` returns 0 placeholder until Task 9), `.gitignore` (`__pycache__/`, `*.pyc`, `.venv/`, `*.sqlite3`, `profile.json`, `settings.json`, `*.log`).
- [ ] **Step 4:** Run `python -m unittest tests.test_registry -v` → expect PASS.
- [ ] **Step 5:** Commit `git add -A && git commit -m "Add package scaffold, paths and registry model with validation"`.

### Task 2: Profile (minimal PII, strict schema)

**Files:**
- Create: `privacy_reclaim/profile.py`
- Test: `tests/test_profile.py`

**Interfaces:**
- Consumes: `paths.ensure_state_dir()`
- Produces:
  - `profile.Profile` dataclass: `name: str`, `email: str`, `city: str | None = None`, `postal_code: str | None = None`, `country: str | None = None`, `birth_year: int | None = None`; property `profile_id -> str` = `hashlib.sha256(self.email.strip().lower().encode()).hexdigest()[:16]`
  - `profile.load_profile(state_dir: Path) -> Profile | None`
  - `profile.save_profile(p: Profile, state_dir: Path) -> None` (JSON `profile.json`, chmod 0600 best-effort)
  - `profile.prompt_profile(input_fn=input, print_fn=print) -> Profile` (interactive; validates)
  - `profile.ProfileError(ValueError)`

**Rules:** name non-empty, no control chars; email must be a valid addr-spec. Shared input validation lives in `privacy_reclaim/mailutil.py` (created in this task; mailer imports it in Task 6). Unknown JSON keys rejected; explicitly reject keys `personnummer`, `cpr`, `ssn`, `social_security_number`, `id_document` with a clear error. `birth_year` int 1900–2020 if present.

- [ ] **Step 1: Failing tests** — roundtrip save/load; `profile_id` stable + case-insensitive; reject control chars in name; reject invalid email; reject unknown/forbidden keys (`personnummer` etc.); file mode 0600 on POSIX (`os.stat().st_mode & 0o777 == 0o600`, skip on Windows); `prompt_profile` with scripted `input_fn`.
- [ ] **Step 2:** Run `python -m unittest tests.test_profile -v` → FAIL.
- [ ] **Step 3:** Implement `mailutil.py` (`sanitize_header(value: str) -> str` raising `ValueError` on `\r \n \0` or any char < 0x20 except space/tab-in-body-not-header — headers: reject all control chars; `validate_address(addr: str) -> str` using `email.utils.parseaddr` + strict addr-spec regex, rejects display names, multiple addresses, control chars) and `profile.py`.
- [ ] **Step 4:** Run tests → PASS. Also `python -m unittest tests.test_registry -v` still PASS.
- [ ] **Step 5:** Commit `"Add minimal profile with strict PII schema and mail input validation"`.

### Task 3: Privacy-safe logging

**Files:**
- Create: `privacy_reclaim/safelog.py`
- Test: `tests/test_safelog.py`

**Interfaces:**
- Consumes: `profile.Profile`
- Produces: `safelog.setup_logging(state_dir: Path, profile: Profile | None = None) -> logging.Logger` (logger name `privacy_reclaim`; file `app.log` 0600 in state dir, level INFO; stderr handler WARNING; no body/PII ever emitted); `safelog.redact(text: str, profile: Profile | None) -> str` (replaces name, email, city, postal_code occurrences with `[REDACTED]`, case-insensitive).

- [ ] **Step 1: Failing tests** — `redact` removes name/email/city/postal occurrences; `setup_logging` file mode 0600 (POSIX); a log record containing profile PII is redacted in file output (use `logging` capture + read file); logger never logs message bodies (workflow passes ids only — asserted here via redact unit behavior).
- [ ] **Step 2:** Run → FAIL.
- [ ] **Step 3:** Implement (custom `logging.Filter` applying `redact` to `record.getMessage()`).
- [ ] **Step 4:** Run → PASS.
- [ ] **Step 5:** Commit `"Add privacy-safe redacting logging"`.

### Task 4: SQLite state — history, state machine, dedup, rate limits, recovery

**Files:**
- Create: `privacy_reclaim/state.py`
- Test: `tests/test_state.py`

**Interfaces:**
- Consumes: `paths`, `registry.dedup_key`
- Produces: `state.StateDB(db_path: Path, now_fn: Callable[[], datetime.datetime] = lambda: datetime.datetime.now())` (injectable clock for tests) with:
  - `record_request(profile_id: str, service_id: str, country: str, request_type: str, endpoint: str, state: str = "pending") -> int`
  - `transition(row_id: int, new_state: str, error_code: str | None = None) -> None` (enforces legal transitions below; raises `StateError` otherwise)
  - `already_requested(profile_id: str, endpoint: str, request_type: str) -> bool` (True if any row in `sending|sent|delivery_uncertain|manual_required|manual_done|removal_confirmed`; `failed` rows do NOT block)
  - `sends_today() -> int` (count of `send_log` entries whose UTC timestamp, converted to local time, falls on `now_fn()`'s local calendar date — D11)
  - `seconds_since_last_send() -> float` (`inf` if none)
  - `record_send() -> None` (inserts UTC ISO timestamp into `send_log`)
  - `recover_interrupted() -> int` (all `sending` → `delivery_uncertain`; returns count)
  - `complete_manual(profile_id: str, service_id: str) -> int` (ALL `manual_required` rows of that service → `manual_done`; returns count; 0 → caller errors), `confirm_removal(profile_id: str, service_id: str) -> int` (ALL `sent`/`manual_done` rows → `removal_confirmed`), `resolve_uncertain(profile_id: str, service_id: str, outcome: str) -> int` (ALL `delivery_uncertain` rows; `outcome` in `sent|failed`) — service-level semantics per D10
  - `history(profile_id: str | None = None) -> list[dict]` (id, service_id, country, request_type, state, created_at, updated_at, error_code — NO endpoint if it is an email? endpoint is a broker address, not user PII: keep it)
  - `close()`

**Schema:** `requests(id INTEGER PK, profile_id TEXT, service_id TEXT, country TEXT, request_type TEXT, endpoint TEXT, state TEXT, error_code TEXT, created_at TEXT, updated_at TEXT)`; `send_log(id INTEGER PK, sent_at TEXT)`; `meta(key TEXT PK, value TEXT)` (schema_version=1). DB file chmod 0600. `sqlite3.connect(..., timeout=10)`; WAL not required; every transition commits immediately (crash safety).

**Legal transitions:** `pending→sending|failed`; `sending→sent|delivery_uncertain|failed`; `failed→sending` (explicit retry); `manual_required→manual_done→removal_confirmed`; `sent→removal_confirmed`; `delivery_uncertain→sent|failed` (via `resolve_uncertain` only). No other transitions.

- [ ] **Step 1: Failing tests** (each named):
  - `test_dedup_blocks_sent`, `test_dedup_blocks_uncertain`, `test_dedup_allows_retry_after_failed`, `test_dedup_shared_endpoint_across_services` (two service ids, same endpoint → second blocked), `test_dedup_scoped_to_profile`.
  - `test_state_machine_legal_and_illegal` (illegal transition raises `StateError`).
  - `test_recovery_marks_sending_uncertain` (insert `sending`, reopen DB, `recover_interrupted()` → 1, state `delivery_uncertain`).
  - `test_rate_limit_daily_persists` (record 5 sends, close, reopen → `sends_today() == 5`).
  - `test_interval_from_persisted_timestamp` (freeze via injected `now_fn` param — add `now_fn: callable = datetime.utcnow`-style injectable clock to StateDB constructor for tests).
  - `test_manual_and_confirm_flow`, `test_resolve_uncertain_only_from_uncertain`.
  - `test_status_commands_multi_row` (service with email `failed` + manual `manual_required`: complete_manual touches only the manual row; confirm after sent+manual_done touches both; no eligible row → returns 0).
  - `test_daily_limit_local_day_boundary` (fixed `now_fn` just after local midnight; a send logged 23:50 previous local day does NOT count; one at 00:05 does).
  - `test_db_file_permissions` (POSIX 0600).
- [ ] **Step 2:** Run → FAIL.
- [ ] **Step 3:** Implement.
- [ ] **Step 4:** Run → PASS.
- [ ] **Step 5:** Commit `"Add SQLite request history, state machine, dedup and persisted rate limits"`.

### Task 5: Templates (sv/da/en, jurisdiction-aware)

**Files:**
- Create: `privacy_reclaim/templates.py`
- Test: `tests/test_templates.py`

**Interfaces:**
- Consumes: `registry.Service`, `registry.Pathway`, `profile.Profile`
- Produces:
  - `templates.choose_language(service: Service, override: str) -> str` (`override` in sv/da/en → itself; `auto` → `service.default_language`)
  - `templates.render_request(service: Service, pathway: Pathway, p: Profile, lang: str) -> tuple[str, str]` (subject, body; plain text UTF-8)

**Content rules (exact):**
- Subject pattern: `Begäran om borttagning av personuppgifter – {name}` (sv) / `Anmodning om sletning af personoplysninger – {name}` (da) / `Request for removal of personal information – {name}` (en). Name sanitized via `mailutil.sanitize_header`.
- Body: courteous, ≤ ~250 words; identifies user with name + email (+ optional city/postal/birth year only if present); states the specific request per `service.rights`; gives a contact email for reply; no threats, no legal demands beyond applicable rights.
- **SE variant:** voluntary removal/blocking first; one conditional sentence referencing GDPR Art. 17 "i den mån GDPR är tillämplig på er behandling" + Art. 12(3) one-month response; service with `rights` containing `gdpr_art17_imy_2026` (MrKoll) additionally cites IMY's 3 Nov 2026 decision factually (no threat language).
- **DK variant:** GDPR Art. 17 request, Art. 21(2) objection where `rights` includes marketing; mentions one-month deadline (Art. 12(3)); notes user will use official secure verification if required (never offers ID by email).
- **US variant:** opt-out/suppression request; ONE conditional sentence: if the service is a CCPA business, treat as deletion request under Cal. Civ. Code § 1798.105; NO GDPR references.
- No template ever asks for or includes personnummer/CPR/SSN; no template includes the SMTP password or full address unless profile has it.
- Unknown lang → `TemplateError`.
- **Jurisdiction×language matrix (fix-round ruling, binding):** the legal-content variant derives ONLY from `service.country`/jurisdiction; `lang` selects the translation. All 3 variants exist in sv, da and en (9 template bodies). A US service NEVER receives GDPR wording in any language; the SE variant keeps voluntary-first + conditional GDPR in any language; the DK variant keeps Art. 17/21 + deadline in any language.

- [ ] **Step 1: Failing tests** — `test_choose_language_auto_and_override`; `test_sv_contains_conditional_gdpr_and_voluntary`; `test_mrkoll_variant_cites_imy` (fixture service with the right flag); `test_da_mentions_art17_and_deadline`; `test_us_no_gdpr_mention` (assert "GDPR" not in body, "1798.105" present); `test_no_sensitive_id_strings` (assert none of "personnummer", "CPR", "SSN" appear as requests for data); `test_subject_sanitized_rejects_crlf` (profile name with `\r\n` → ValueError); `test_optional_fields_omitted_when_absent`; `test_unknown_language_raises`.
- [ ] **Step 2:** Run → FAIL.
- [ ] **Step 3:** Implement (template strings as module constants per language; Brain reviews exact wording in Phase 6).
- [ ] **Step 4:** Run → PASS.
- [ ] **Step 5:** Commit `"Add jurisdiction-aware sv/da/en request templates"`.

### Task 6: Mailer — message building, injection guards, TLS-only send

**Files:**
- Create: `privacy_reclaim/mailer.py`
- Test: `tests/test_mailer.py`

**Interfaces:**
- Consumes: `mailutil`, `profile.Profile`, `state.StateDB` (no — mailer is stateless; workflow owns state)
- Produces:
  - `mailer.SmtpConfig` dataclass: `host: str`, `port: int`, `username: str`
  - `mailer.SendResult` dataclass: `status: str` (`sent|delivery_uncertain|failed`), `detail: str` (non-sensitive: exception class name + SMTP code only, NEVER body/PII)
  - `mailer.build_message(p: Profile, to_addr: str, subject: str, body: str) -> email.message.EmailMessage` (From = p.email, To = to_addr, Subject sanitized, Date + Message-ID via email.utils, MIME text/plain UTF-8, no CC/BCC)
  - `mailer.send_message(config: SmtpConfig, password: str, message: EmailMessage) -> SendResult` (no pacing here — the 60s interval is owned by workflow, Task 8)

**Send algorithm (exact):**
1. Validate `to_addr` and From via `mailutil.validate_address`; sanitize subject; any failure → `SendResult("failed", ...)` BEFORE creating any SMTP object.
2. Port 465 → `smtplib.SMTP_SSL(host, port, context=ssl.create_default_context(), timeout=30)`; port 587 → `smtplib.SMTP(...)` then `ehlo`, `starttls(context=ssl.create_default_context())` (mandatory — if STARTTLS unsupported → `failed`, quit); other ports → `failed` (no plaintext path).
3. `login(username, password)`; auth failure → `failed`.
4. `smtp.send_message(message)` — classify exceptions EXACTLY: `SMTPRecipientsRefused`, `SMTPSenderRefused`, `SMTPAuthenticationError` → `failed` (message definitively not accepted); `TimeoutError`, `OSError`, `SMTPServerDisconnected`, any other `SMTPException` → `delivery_uncertain` (conservative: ambiguity is never auto-retried). Success → `sent`.
5. Always `quit()` in `finally` (best-effort).
6. Password never appears in `detail`, logs, or exceptions text (catch and strip).

- [ ] **Step 1: Failing tests** (all SMTP via `unittest.mock.patch("smtplib.SMTP")` / `SMTP_SSL`; additionally patch `socket.create_connection` to raise `AssertionError("network in test")` as a safety net):
  - `test_build_message_headers` (From/To/Subject/Date/Message-ID present; no Cc/Bcc).
  - `test_header_injection_rejected_before_smtp` (name/subject/addr with `\r\nBcc:` → failed result, mocked SMTP constructor NOT called).
  - `test_port_587_starttls_with_default_context` (assert `starttls` called with context where `check_hostname is True` and `verify_mode == ssl.CERT_REQUIRED`).
  - `test_port_465_ssl`, `test_starttls_unsupported_fails_closed`, `test_plaintext_port_rejected` (port 25 → failed, no connection).
  - `test_auth_failure_is_failed`, `test_recipients_refused_is_failed`, `test_timeout_after_data_is_uncertain`, `test_disconnect_is_uncertain`, `test_success_is_sent`.
  - `test_password_not_in_detail_or_logs` (force exception containing password string; assert absent from result.detail).
  - `test_bad_cert_fails` (mock starttls raising `ssl.SSLCertVerificationError` → failed).
- [ ] **Step 2:** Run → FAIL.
- [ ] **Step 3:** Implement.
- [ ] **Step 4:** Run → PASS.
- [ ] **Step 5:** Commit `"Add TLS-only mailer with injection guards and delivery classification"`.

### Task 7: Guided manual workflows

**Files:**
- Create: `privacy_reclaim/manual.py`
- Test: `tests/test_manual.py`

**Interfaces:**
- Consumes: `registry.Service`, `registry.Pathway`
- Produces: `manual.render_guide(service: Service, pathway: Pathway, lang: str) -> str` — printable step-by-step guide: official URL, numbered `pathway.steps`, identity requirements stated plainly ("requires BankID/MitID — complete this yourself on the official site"), what to expect (response window), limitations; ends with the exact CLI command to mark completion: `python privacy_reclaim.py --complete-manual {service.id}`. Never asks the CLI to collect ID documents. `manual.supported(pathway) -> bool` (type in manual_form/self_service, or email with verified=False).

- [ ] **Step 1: Failing tests** — guide contains endpoint URL and all steps; BankID/MitID warning present when `identity_required` includes them; completion command present; unverified email pathway renders as manual-only guide with warning; unsupported (verified email) returns False from `supported`.
- [ ] **Step 2:** Run → FAIL.
- [ ] **Step 3:** Implement.
- [ ] **Step 4:** Run → PASS.
- [ ] **Step 5:** Commit `"Add guided manual removal workflows"`.

### Task 8: Workflow — plan, preview, execute

**Files:**
- Create: `privacy_reclaim/workflow.py`
- Test: `tests/test_workflow.py`

**Interfaces:**
- Consumes: registry, profile, state, templates, mailer, manual
- Produces:
  - `workflow.PlannedRequest` dataclass: `service: Service`, `pathway: Pathway`, `kind: str` (`email|manual`), `skip_reason: str | None`
  - `workflow.plan_requests(services: list[Service], p: Profile, db: StateDB, limit: int) -> list[PlannedRequest]`
  - `workflow.preview(planned: list[PlannedRequest], p: Profile, lang_override: str) -> str`
  - `workflow.execute_email(planned: list[PlannedRequest], p: Profile, db: StateDB, config: SmtpConfig, password: str, lang_override: str, sleep_fn=time.sleep) -> dict` (summary counts; sequential; interval timing comes from `db.seconds_since_last_send()`)
  - `workflow.record_manual(planned: list[PlannedRequest], p: Profile, db: StateDB) -> None`

**Planning rules (exact):** for each active service, select ONE primary pathway per D9: verified email if available, else the first manual pathway in registry order; list other pathways in the preview as optional alternatives (not auto-planned). Email pathway usable only if `verified is True`; otherwise the service falls back to manual. Skip with reason when: `db.already_requested(profile_id, dedup_key(pathway), request_type)` (reason `duplicate`); service `status != active` (reason `inactive`); daily cap reached (reason `daily_limit`, email only); per-run email count would exceed `min(limit, MAX_PER_RUN)` (reason `run_limit`). Manual requests are NOT counted against email limits but ARE deduped. Shared endpoints: second brand with same dedup_key → `duplicate` even within one run (plan must dedup intra-run too).

**Execute rules (exact):** for each email plan in order: check `seconds_since_last_send() < 60` → `sleep_fn(remaining)`; `record_request(..., state="pending")` → `transition(sending)` (committed) → `send_message` → map result: sent→`sent` + `record_send()`; uncertain→`delivery_uncertain` + `record_send()` (an uncertain send may have consumed a daily slot — count it, anti-spam conservative); failed→`failed` (no record_send). Stop the run after 3 consecutive `failed` results (circuit breaker). Manual plans: `record_request(..., state="manual_required")` + print guide. No CC/BCC, one recipient per message, sequential.

- [ ] **Step 1: Failing tests** (mock mailer.send_message and sleep_fn; StateDB in tmp dir):
  - `test_plan_primary_pathway_precedence` (service with verified email + self-service → one email plan; alternatives listed in preview, not planned; service with unverified email + form → manual plan).
  - `test_plan_skips_duplicate_across_runs` (seed sent row; plan → skip_reason duplicate).
  - `test_plan_shared_endpoint_intra_run_dedup` (dk-a + dk-b same endpoint → one email plan, one duplicate skip).
  - `test_plan_unverified_email_becomes_manual`.
  - `test_plan_inactive_skipped`.
  - `test_plan_daily_limit` (seed 5 send_log rows → email plans skipped daily_limit; manual still planned).
  - `test_plan_run_limit_and_limit_cap` (`limit=2` → max 2 email plans; `limit=9` rejected upstream in CLI, plan clamps to 5).
  - `test_execute_state_transitions_sent` (row ends `sent`, send_log +1).
  - `test_execute_uncertain_no_resend` (mock uncertain → row `delivery_uncertain`, send_log +1, second execute plans duplicate-skip).
  - `test_execute_interval_sleep` (last send 10s ago → sleep_fn called with ~50).
  - `test_execute_circuit_breaker_after_3_failures`.
  - `test_execute_crash_recovery` (simulate: row left `sending`, new StateDB → recover → uncertain; next plan skips).
  - `test_preview_shows_recipient_and_full_body` (preview contains to-addr and body text; preview itself sends nothing, writes nothing).
  - `test_record_manual_creates_manual_required`.
- [ ] **Step 2:** Run → FAIL.
- [ ] **Step 3:** Implement.
- [ ] **Step 4:** Run → PASS.
- [ ] **Step 5:** Commit `"Add request planning, preview and sequential execution with dedup and limits"`.

### Task 9: CLI wiring + safety gates

**Files:**
- Create: `privacy_reclaim/cli.py`
- Modify: `privacy_reclaim.py` (real main)
- Test: `tests/test_cli.py`

**Interfaces:**
- Consumes: everything above
- Produces: `cli.main(argv: list[str] | None = None, registry_dir: Path | None = None) -> int` (0 ok, 1 runtime error, 2 usage/safety refusal; `registry_dir` override exists for tests, defaults to `paths.registry_dir()`)

**Flags (exact):** `--se --dk --us --eu --all` (multi-select; `--all` = SE+DK+US+EU; no country flag → error listing usage, exit 2 — EXCEPT status/list/init/confirm/complete-manual/resolve which need no country); `--list`, `--status`, `--dry-run`, `--send`, `--limit N` (1..5, else exit 2), `--language sv|da|en|auto` (default auto), `--init`, `--confirm ID`, `--complete-manual ID`, `--resolve ID {sent,failed}`. `--send` + `--dry-run` → dry-run wins (print notice). `--send` requires `sys.stdin.isatty()` else exit 2. Country flags use standard codes; `--de` is NOT a valid flag (argparse rejects; help text notes DE reserved).

**Behavior:** default (country flags, no `--send`) = dry-run preview. `--send`: build plan → print preview (recipients + full bodies + manual guides) → prompt `Type SEND to authorize:` via input() → must equal exactly `SEND` else abort (exit 0, nothing sent) → SMTP settings: load `settings.json` (host/port/username, non-secret) or prompt; password via `getpass.getpass()` → execute. `--list`: table id/name/country/methods/last_verified/status (+ `UNVERIFIED` marker). `--status`: history table (service, country, type, state, updated_at). `--init`: prompt_profile + save. `--confirm/--complete-manual/--resolve`: state updates only, print result; unknown id → exit 1. All runs: `setup_logging`, `recover_interrupted()` first, state dir ensured. EU empty → informational message. Exit codes as above; errors printed WITHOUT PII.

- [ ] **Step 1: Failing tests** (patch `smtplib.SMTP`/`SMTP_SSL` + `socket.create_connection` safety net; patch `getpass.getpass`, `input`, `sys.stdin.isatty`; tmp state dir via `PRIVACY_RECLAIM_HOME` monkeypatched env; fixture registries via `registry_dir` override param on main? — add optional `registry_dir` param to `main(argv, registry_dir=None)` for tests):
  - `test_default_is_dry_run_no_db_writes_no_smtp` (run `--se`; assert DB has zero rows, SMTP mocks untouched, output contains preview).
  - `test_dry_run_beats_send`.
  - `test_send_requires_tty` (isatty False → exit 2, no SMTP).
  - `test_send_requires_typed_authorization` (input returns "yes" → abort, no SMTP; returns "SEND" → proceeds with mocked SMTP).
  - `test_multi_country_selection` (`--se --dk --us` plans all three).
  - `test_all_includes_eu_message`.
  - `test_limit_rejects_six` (exit 2).
  - `test_language_override` (`--dk --language en` → English body in preview).
  - `test_list_and_status` (seed DB; assert table content, no PII).
  - `test_confirm_complete_manual_resolve` (state transitions via CLI; resolve only from uncertain).
  - `test_de_flag_rejected` (exit 2).
  - `test_no_country_flag_usage_error`.
  - `test_second_run_skips_sent` (full mocked send run, then second `--se --send` with SEND → duplicate skip, SMTP not called again).
  - `test_init_creates_profile`.
- [ ] **Step 2:** Run → FAIL.
- [ ] **Step 3:** Implement.
- [ ] **Step 4:** Run full suite `python -m unittest discover -s tests -v` → PASS.
- [ ] **Step 5:** Commit `"Add CLI with dry-run default, explicit send authorization and status management"`.

### Task 10: Real registries from verified research

**Files:**
- Create: `registries/se.json`, `registries/dk.json`, `registries/us.json`, `registries/eu.json`
- Test: `tests/test_real_registries.py`

**Interfaces:**
- Consumes: `registry.load_registry`, `research/02..04-*.md` (authoritative data source)
- Produces: the 15 MVP services per D4 with all schema fields, sources + verification dates from research.

**Rules:** transcribe ONLY from research reports (no new invention). Re-fetch each email source URL and each policy URL with webfetch where possible; set `verified: true` only on direct official-page confirmation; otherwise `verified: false` + note (D6). Krak/DGS: distinct entries, same canonical company, shared email endpoint (`Privacy@krak.dk` — verify case/exact form from research), separate self-service pathways. Intelius: canonical `us-intelius`, note PeopleConnect shared suppression; `aliases: ["truthfinder", "instantcheckmate", "ussearch"]` recorded as notes/aliases (not separate MVP entries). PeopleFinders: manual_form only (email explicitly refused — record in limitations). Ratsit/Merinfo email pathways per research. MrKoll: `rights` includes `gdpr_art17_imy_2026`. 118.dk: NOT included; replacement justification lives in research + SUPPORTED_SERVICES.md. EU: `{"country":"EU","services":[]}`.

- [ ] **Step 1: Failing tests** — `test_all_registries_validate` (load each via `registry.load_registry`, zero validation errors); `test_mvp_counts` (SE=5, DK=5, US=5, EU=0); `test_required_metadata` (every service: ≥1 source URL, ISO last_verified, https policy URL, non-empty limitations); `test_no_unverified_email_sent_path` (every email pathway with verified=False has notes); `test_shared_endpoints_present` (krak/dgs email dedup_key equal; intelius endpoint is suppression.peopleconnect.us); `test_peoplefinders_no_email_pathway`; `test_fictitious_free` (no `example.com` in real registries; no private-person data — only company contacts).
- [ ] **Step 2:** Run → FAIL.
- [ ] **Step 3:** Populate registries; re-verify URLs (log fetch results in research files as addenda); implement.
- [ ] **Step 4:** Run → PASS + full suite PASS.
- [ ] **Step 5:** Commit `"Add verified SE/DK/US broker registries with sources and verification dates"`.

### Task 11: Documentation + license

**Files:**
- Create: `README.md` (overwrite stub), `SECURITY.md`, `PRIVACY.md`, `LEGAL.md`, `CONTRIBUTING.md`, `SUPPORTED_SERVICES.md`, `CONTRIBUTING_BROKERS.md`, `LICENSE` (MIT, "Copyright (c) 2027 Moe / privacy-reclaim contributors" — confirm name with user at approval)

**Content requirements:**
- README: what it is/isn't; install (Python 3.11+, no deps); OS support (Linux/Windows/macOS); ALL flags + the spec's exact examples (`python privacy_reclaim.py --se`, `--dk --language da`, `--se --dk --us`, `--all --dry-run`, `--status`); documented test command `python -m unittest discover -s tests -v`; documented demo command `python privacy_reclaim.py --all --dry-run`; request-history behavior; SMTP setup guidance (app passwords, TLS ports 465/587, getpass); limits (5/5/60s); state location; "removal not guaranteed" limitations.
- LEGAL.md: verified facts vs interpretation, per jurisdiction; GDPR Arts. 12/17/21 + 17(3) exceptions; C-199/24 and IMY Nov 2026 (appeal status, dates, source URLs); Swedish utgivningsbevis system; Danish § 3 stk. 4/8; US state-law applicability + CCPA thresholds/exceptions + DROP; deletion vs suppression vs delisting vs correction vs marketing opt-out; "not legal advice"; source URLs + verification dates from research/05.
- SECURITY.md: threat model table (from this plan), TLS policy, injection guards, state permissions, credential handling, vulnerability reporting (GitHub issues, no sensitive data in reports).
- PRIVACY.md: local-only architecture, no telemetry, minimal PII schema, what is stored where, log redaction, fictitious fixtures.
- SUPPORTED_SERVICES.md: table of 15 services (country, methods, verification date, limitations incl. 118.dk→Findvirk replacement justification, shared-endpoint notes).
- CONTRIBUTING.md + CONTRIBUTING_BROKERS.md: dev setup, TDD workflow, how to add/re-verify a service (primary sources only, exact schema, verification checklist, never invent addresses, web content is untrusted data), how to report outdated info.
- [ ] **Step 1:** Write docs (no tests; reviewer gate = Brain Phase 6 legal-accuracy check).
- [ ] **Step 2:** Verify every command printed in README actually runs (dry-run + unittest) — paste real output into commit message body or PR notes.
- [ ] **Step 3:** Commit `"Add documentation, legal notes and MIT license"`.

### Task 12: Final verification (Brain-led, worker executes)

- [ ] Worker runs the EXACT README commands: `python privacy_reclaim.py --all --dry-run` and `python -m unittest discover -s tests -v`; captures real output.
- [ ] Worker runs a full mocked `--send` smoke test via CLI tests (no real email, ever).
- [ ] Brain targeted review: mailer TLS/injection code, state transitions, template legal wording (sv/da/en), registry verified-flags, log redaction, docs accuracy vs research.
- [ ] Fix findings (worker), re-run suite, final small commits.
- [ ] Report: confirmed facts vs limitations; nothing pushed.

## MVP acceptance criteria (all must hold)

1. `python privacy_reclaim.py --se` (no other flags) previews only: zero DB writes, zero SMTP connections (test-proven).
2. `--se --dk --us`, `--all`, `--eu`, `--list`, `--status`, `--dry-run`, `--send`, `--limit`, `--language sv|da|en|auto` all work as specified; multiple countries in one run; `--de` rejected.
3. `--send` without TTY → refusal; without typed `SEND` → nothing sent; `--dry-run` overrides `--send`.
4. 15 real services (5 SE / 5 DK / 5 US) with sources + verification dates; EU reserved empty; unverified emails never sent.
5. Shared endpoints (Krak/DGS email; PeopleConnect) deduped within and across runs; aliases never cause double requests.
6. A successfully sent request is never automatically resent; `delivery_uncertain` never auto-retried; crash-left `sending` rows become `delivery_uncertain` on next run.
7. Limits 5/run, 5/day, 60s interval enforced and persisted across restarts; `--limit` cannot raise caps; sequential sends only.
8. States distinguish pending/sending/sent/delivery_uncertain/failed/manual_required/manual_done/removal_confirmed; `sent` is never presented as removal success.
9. TLS with certificate validation mandatory; no plaintext path; password only via getpass, never stored/logged.
10. Header injection (CRLF/NUL/control) rejected before SMTP; recipients only from registry; no CC/BCC.
11. No personnummer/CPR/SSN/ID fields accepted anywhere; strong-ID routes are guided-manual with official URLs.
12. State outside repo, 0700/0600 where supported; logs redact PII; no bodies logged by default.
13. Templates: sv/da/en, auto by recipient + override; SE voluntary-first with conditional GDPR; US no GDPR; no threatening language.
14. Full unittest suite passes offline with all SMTP mocked and a socket safety net; documented README commands run with real output shown.
15. All seven docs + LICENSE present; legal claims match research evidence with URLs/dates; no compliance or removal promises.
16. Small local commits per task; no `git push` anywhere.

## Open questions for approval (Phase 3)

1. **D1 extra flags** (`--init`, `--confirm`, `--complete-manual`, `--resolve`) — needed for manual/confirmation tracking. OK?
2. **D2 state location** `~/.privacy-reclaim` (avoids `~/.local` per your global rule). OK?
3. **D3 MIT** license (Apache-2.0 fallback). OK? And confirm copyright name for LICENSE.
4. **D4 Findvirk** replaces closed 118.dk; Krak+DGS both listed with shared-endpoint dedup (5 entries, 4 controllers). OK?
5. **Swedish template stance:** voluntary-first + conditional GDPR Art. 17; MrKoll cites IMY decision (appeal noted in LEGAL.md). OK?
6. **US MVP is manual-heavy** (forms + email-confirmation); email only for Whitepages/Spokeo/BeenVerified where verified. OK?
7. **D6 verification policy:** search-index-only evidence starts `verified: false` (manual-only) until re-fetched; Cloudflare-blocked pages may need a quick browser check with you in Phase 6. OK?
8. **D9–D11 (builder-check outcomes):** primary-pathway precedence (verified email first, faster self-service shown as alternative); service-level semantics for `--confirm`/`--complete-manual`/`--resolve`; daily limit counted on the local calendar day. OK?
