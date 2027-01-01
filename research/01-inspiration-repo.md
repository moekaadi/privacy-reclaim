# Inspiration repo research: `gary23w/f-ck_data_brokers`

**Verification date (all fetched pages): 2027-01-01**

## Sources fetched (actual URLs)

| What | URL | Result on 2027-01-01 |
|---|---|---|
| Repository page / README | https://github.com/gary23w/f-ck_data_brokers | 200, public repo, "MIT license" shown in sidebar |
| Raw README | https://raw.githubusercontent.com/gary23w/f-ck_data_brokers/main/README.md | 200, full text fetched |
| LICENSE (main) | https://raw.githubusercontent.com/gary23w/f-ck_data_brokers/main/LICENSE | 200, MIT text |
| LICENSE (master) | https://raw.githubusercontent.com/gary23w/f-ck_data_brokers/master/LICENSE | 200, identical MIT text |
| pyproject.toml (main) | https://raw.githubusercontent.com/gary23w/f-ck_data_brokers/main/pyproject.toml | 200 |
| GitHub contents API (src dir) | https://api.github.com/repos/gary23w/f-ck_data_brokers/contents/src/fuck_data_brokers | 403 (not used for conclusions) |

No web search was needed; the given repo name is correct. Nothing was downloaded or
executed; no git commands were run. `~/.../privacy-reclaim/research/` existed and was
empty before this report.

## 1. License verdict (VERIFIED)

- A `LICENSE` file **exists** and is fetchable on both `main` and `master`.
- Exact license: **MIT License**
- Copyright line: `Copyright (c) 2026 The fuck_data_brokers contributors`
- The LICENSE text is the standard MIT text (permission granted to use, copy, modify,
  merge, publish, distribute, sublicense, sell; condition: the copyright notice and
  permission notice must be included in all copies or substantial portions).
- README also states: "MIT. Take it, change it, share it. The broker list is a public
  record published by the State of California and is not covered by this license."
- `pyproject.toml` declares `license = "MIT"` and `license-files = ["LICENSE"]`.

Interpretation / caveats:
- Code reuse is permitted under MIT with attribution (retain the copyright + permission
  notice in any copy or substantial portion).
- The README's exclusion of the broker list from the MIT license is a stated claim by
  the project; the underlying registry data (California, Oregon, Texas) comes from
  public government registries. We should not copy their compiled `brokers.json`
  wholesale; independently fetching public registries is cleaner. Unverified whether
  state registry terms impose conditions — check before importing data.

## 2. Architecture and features (from README + pyproject; VERIFIED as README claims)

### Language / packaging
- Python, standard library only; `dependencies = []`, `requires-python = ">=3.8"`.
- "One Python file. No dependencies." Also distributed as an installable package
  (`pip install fuck-data-brokers`, console script `fuck-data-brokers`).
- Source layout: `src/fuck_data_brokers/`, data in `src/fuck_data_brokers/data/`,
  tests in `tests/`, docs in `docs/`. Top-level launcher `fuck_data_brokers.py`.
- Type-annotated; ships `py.typed`; checked with `basedpyright`.
- Tests: `python -m unittest`, using made-up people/brokers, no network.
- CI: tests on Linux/Windows/macOS, leak check to prevent committing paths, real
  emails, phone numbers or keys; hourly registry update job; weekly dependency check.

### How requests are produced and sent
- Generates deletion/opt-out letters per broker and per jurisdiction, quoting local
  law; letters are written 20 at a time.
- Sending options: (a) offline `send.html` page with mailto/copy buttons; (b) tool
  sends via SMTP/IMAP using user's own mailbox (app passwords; Gmail, iCloud, Yahoo,
  Proton Bridge, custom servers); (c) Microsoft Graph OAuth; (d) Gmail API OAuth;
  (e) SimpleLogin reverse-alias relay.
- Reads replies (paste into `reply`, or IMAP/Graph/Gmail `inbox`), classifies common
  broker responses ("deleted", "no records", "send ID", "use our form", "confirm link",
  etc.), drafts answers, reminders, chase logic, and complaint instructions.
- Web forms: `forms` builds a page linking each broker's form with copy buttons; user
  manually fills, solves CAPTCHA and submits. `checkform` only reads the form page
  without cookies/personal details and never submits.

### Brokers / jurisdictions
- Bundled broker list compiled from public registries: California CPPA, Oregon DFR,
  Texas Secretary of State (>700 companies; README elsewhere refers to nearly 900
  companies incl. additional sources). Optional manual Oregon/Texas import; live
  California fetch when requested; Vermont not bundled.
- Location-specific laws/templates mentioned: California (CCPA/CPRA, DROP), EU/UK GDPR,
  Austria, Germany (BDSG), Netherlands, Sweden, France, Belgium, Portugal, Switzerland
  (FADP), Türkiye (KVKK), Thailand (PDPA), Vietnam (Law 91/2025), Australia (APP),
  Nepal, Bhutan, plus special letters for mainland China, Hong Kong, Macao, Taiwan
  (mentioned in FAQ). README links topic tags for LGPD/PIPEDA but no template detail
  was verified in fetched text.
- Opt-out types (`--type people-search`, `--optout listing`), excluding app/platform
  entries by default, `skip`, `add`, `fix` for corrections. Some brokers require
  browser/device ID and are explicitly skipped / handled manually (`more`).

### Templates
- README contribution notes describe `PLACES`, `LAW_TEXT`, `REGULATOR` in one file:
  place entries, letter wording, complaint routes, plus an optional German first-letter
  review docs. Letters are firm/legal, not rude. Template text not individually fetched
  (no need; README-level summary only).

### Deduplication / state
- Single local state file `state.json` in `~/.fuck_data_brokers` (overridable via
  `FDB_HOME`), outbox beside it. "Nothing is uploaded anywhere."
- `auto` "never writes to the same broker twice"; `optout-all` combines duplicate
  registry entries for the same broker; `list` shows shared-email/subsidiary
  relationships, with each company getting its own letter.
- Request references (`req-...`) track submitted forms; `sent all`, `sent REF`.

### Rate limits / pacing
- Writes 20 letters per batch. On SMTP refusal one letter stays queued and others
  still send; **three refusals in a row stop the run**. Weekly cron recommended.
- No explicit per-second rate limiting documented in the fetched text.
- Reminders: 30-day reminder mentioned; final notice with 7 days after refusal.

### Credentials / privacy posture
- No hardcoded credentials observed in README or pyproject. Secrets come from env
  vars (`FDB_SMTP_PASS`, `FDB_IMAP_*`, `FDB_GMAIL_CLIENT_SECRET`,
  `FDB_GRAPH_ACCESS_TOKEN`, `FDB_SIMPLELOGIN_API_KEY`, etc.), system password
  managers, or are forgotten after exit by default. `--remember` opts into storing.
- Self-described actions it will never do: send street address/birthday/ID, click
  links in broker emails, solve CAPTCHAs, write to a broker twice with the same
  request, or claim deletion when only a letter was sent.
- Privacy-relevant risk notes (interpretation): the letter necessarily discloses
  name/email/(optional location) to brokers, including brokers that may not hold the
  user; users can leave location blank and select recipients. `checkform` performs
  outbound requests to broker sites (no cookies/personal data). State is local and
  file-permission consciousness is mentioned (FDB_HOME must not be group/world
  writable on POSIX). No scraping of broker listings beyond fetching registries/forms;
  no CAPTCHA bypass. No obvious privacy-unsafe hardcoded credentials found.
- Promotional content: README markets the author's paid service "Agent Garrett" and
  links a Discord/site; this is ordinary promotion, not an instruction to an AI agent.
  No prompt-injection text addressed to an AI was found in fetched pages.

## 3. What we may legally reuse (interpretation)

- **Ideas, facts, workflows and legal-reference structure: freely usable** (ideas and
  facts are not copyrightable; MIT code is permissive anyway).
- **Code: reusable under MIT** provided we retain the MIT copyright notice and
  permission notice in any copies or substantial portions of their software. Since we
  intend to write independent code, we can use it as inspiration without copying; if
  any code is copied verbatim we must add the MIT notice/attribution.
- **Their compiled broker list (`brokers.json`) and docs**: README claims the broker
  list is excluded from the MIT license. Do **not** copy that dataset wholesale; fetch
  the public registries ourselves and verify registry terms. Individual facts (broker
  names/URLs from public records) are not copyrightable, but the compilation may be
  treated differently.
- **Legal letter text**: if copied substantially from their templates, safest to treat
  as MIT-covered or write our own from law/regulator sources. We plan independent
  wording, so low risk. Quote laws from official sources as README itself recommends.
- **Policy / README prose**: avoid copying long passages; summarize instead.
- Attribution string if reusing code:
  `Copyright (c) 2026 The fuck_data_brokers contributors` + MIT license text.

## 4. Unresolved questions / limitations

- Did not fetch the full source code, so architecture details beyond README/pyproject
  (e.g., exact modules, actual rate-limit implementation, template storage format) are
  unverified.
- GitHub contents API returned 403, so file-level source tree was not enumerated.
- README middle sections were partially truncated by the fetch tool, but a full raw
  README fetch succeeded and was reviewed; any detail not in the raw README was not
  asserted.
- Registry/state data licensing beyond the project's own statement was not verified.
- Not verified: actual broker count (README mentions "600 and more", ">700", "nearly
  900" in different places), all supported country list, whether SMTP has implicit
  throttling in code.
