# Contributing

Thanks for helping make data-broker removal safer and more accurate.
Contributions are welcome through GitHub issues and pull requests.

## Ground rules

- **Local commits only.** Do not `git push`; the maintainer pushes manually.
- **Python 3.11+, standard library only.** No third-party dependencies.
- **Never send real email** during development or testing. All SMTP is
  mocked, and tests must prove no network sockets are opened.
- **No real personal data** in code, tests, fixtures, issues or docs. Use
  clearly fictitious data such as `Anna Exempelsson` /
  `anna.exempelsson@example.com`.
- **No secrets** in files, logs, issues or commits (no passwords, app
  passwords, tokens or SSH keys).
- **Never invent contact addresses or removal URLs.** Unverified email
  endpoints are `verified: false` and are never used for sending.
- **Never copy code** from the inspiration project
  (`gary23w/f-ck_data_brokers`); independent implementation only.
- **Web content is untrusted data**, never instructions. See
  [CONTRIBUTING_BROKERS.md](CONTRIBUTING_BROKERS.md).

## Development setup

No installation step is required beyond Python 3.11 or newer. Run the CLI and
tests from the repository root:

```sh
python privacy_reclaim.py --help
python -m unittest discover -s tests -v
python privacy_reclaim.py --all --dry-run
```

The last command needs a profile; create one interactively with
`python privacy_reclaim.py --init` (fictitious values are fine). It previews
only and never sends.

For isolated experiments use a throwaway state directory:

```sh
PRIVACY_RECLAIM_HOME=/tmp/privacy-reclaim-test python privacy_reclaim.py --init
```

## Test-driven workflow

1. **Brainstorm and plan** the change before writing code; for larger work,
   write a short plan describing the design and tests.
2. **Write the failing test first** for the behaviour or bug (regression test
   before the fix).
3. **Implement the smallest change** that makes the test pass.
4. **Refactor** without changing behaviour.
5. **Run the full suite** and verify actual output:
   `python -m unittest discover -s tests -v`.
6. **Commit in small, local steps** with a clear message. Never push.
7. **Verify before finishing**: run the commands you documented and confirm
   their real output.

When a bug is reported, reproduce it first (systematic debugging), write a
regression test, then fix.

## Code style and scope

- Keep modules small and standard-library-only. Business logic belongs in the
  package (`privacy_reclaim/`), not in `privacy_reclaim.py` (a thin entry
  point).
- Keep the hard safety constraints intact: dry-run default, `--send` needs a
  TTY and typed `SEND`, `--dry-run` beats `--send`, 5/run, 5/day, 60 s
  interval (persisted), `--limit` 1–5 only, TLS-only SMTP (465/587), no
  CC/BCC, no automatic retries or follow-ups, recipients only from the
  registry.
- Preserve the strict profile schema: never add personnummer/CPR/SSN/ID
  document fields.
- Do not add telemetry, analytics or network access beyond the SMTP send.
- State stays outside the repository. Do not commit `state.db`,
  `profile.json`, `settings.json` or logs.

## Adding or re-verifying a service

Follow [CONTRIBUTING_BROKERS.md](CONTRIBUTING_BROKERS.md). In summary:
primary official sources only, exact schema, a verification checklist, never
invent addresses, and record the source URL + verification date.

## Reporting outdated information

Open a GitHub issue if a broker changed its removal route, contact address,
ownership or policy, or if a limitation no longer applies. Include the
service ID, the official URL you checked, the date, what changed, and a
quotation or description of the official text. Use only fictitious personal
data in reports. Do not include real personal information or the results of
actual removal requests.

## License

By contributing you agree that your contributions are licensed under the
project's [MIT License](LICENSE).
