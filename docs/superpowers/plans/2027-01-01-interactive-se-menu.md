# Interactive Swedish Menu Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** No-args default opens an interactive Swedish-broker checklist in the terminal; a one-line bootstrap runs it without cloning.

**Architecture:** New `privacy_reclaim/menu.py` (numbered REPL over the existing registry/state modules, injectable I/O) wired into `cli.main` only when argv is empty and TTY; new root `run.py` downloads the repo tarball to a cache dir and launches the menu in-process. Existing MVP untouched.

**Tech Stack:** Python 3.11+ stdlib only (`webbrowser`, `urllib.request`, `tarfile`, `sqlite3` via existing StateDB).

**Spec:** `docs/superpowers/specs/2027-01-01-interactive-se-menu-design.md`

## Global Constraints

- Stdlib only, Python 3.11+; no new dependencies.
- "No real emails or network in tests (mock webbrowser/urllib + existing socket safety net); fictitious fixtures; state outside repo; never push; small local commits."
- Every existing flag and all 155 existing tests unchanged and green.
- Menu never sends email; browser opening is user-initiated only.
- Swedish services only this round; no pre-fill, no clipboard, no curses.
- Test command: `python -m unittest discover -s tests -v`.

## Review Focus

1. Zero args in a non-TTY (pipe/cron) must never block on `input()` → exit 2 (Task 2).
2. Corrupt/missing SE registry at menu entry → clean exit 1, no traceback (Task 2).
3. `d N` on a service with several history rows acts on the LATEST state; no `StateError` escapes as a traceback (Task 1).
4. Tarball members with `..`/absolute paths/symlinks are rejected; nothing is written outside the cache dir (Task 3).
5. Download failure (offline/404/TLS error) → clean non-PII error, exit 1, no partial extraction presented as usable (Task 3).

---

### Task 1: Menu module

**Files:**
- Create: `privacy_reclaim/menu.py`
- Test: `tests/test_menu.py`

**Interfaces:**
- Consumes: `registry.Service`/`Pathway` (`.id`, `.display_name`, `.pathways`, `.status`), `profile.Profile` (`.name`, `.email`, `.profile_id`), `state.StateDB` (`.history(profile_id)`, `.record_request(...)`, `.complete_manual(...)`, `.confirm_removal(...)`), fixture registry `tests/fixtures/registry_se.json` via `load_registry("SE", Path("tests/fixtures"))`.
- Produces: `run_menu(services: list[Service], p: Profile, db: StateDB, input_fn=input, print_fn=print, open_fn=webbrowser.open) -> int` (always 0 on quit/EOF); `DONE_STATES = ("manual_done", "removal_confirmed")`; `_removal_url(service) -> str | None` (first `self_service` endpoint, else first `manual_form` endpoint, else None).

- [ ] **Step 1: Write failing tests** (fixture services; tmp StateDB; scripted `input_fn` list; `open_fn`/`print_fn` capture lists)

```python
def test_number_opens_official_url_and_shows_identity():
    # inputs ["1", "q"]; assert open_fn called once with the fixture's
    # self_service URL; captured output contains p.name and p.email; rc == 0

def test_done_tick_mappings():
    # no row -> d creates manual_required then manual_done (latest state manual_done)
    # seeded manual_required -> manual_done
    # seeded sent -> removal_confirmed ; seeded manual_done -> removal_confirmed
    # seeded removal_confirmed -> notice printed, state unchanged
    # verify via db.history(p.profile_id) latest row per service

def test_done_uses_latest_of_multiple_rows():
    # seed failed then manual_required rows for same service; d -> manual_done, no exception

def test_filter_cycle_all_todo_done():
    # one done service + one not-started; "f" shows only todo, "f" only done, "f" all

def test_bad_input_hints_and_eof_quits():
    # inputs ["x", "d 99", "d", ""] -> hint lines, no crash, then "q" -> rc 0
    # input_fn raising EOFError -> rc 0 ; KeyboardInterrupt -> rc 0

def test_removal_url_prefers_self_service_then_form():
    # service with only manual_form -> form URL; no manual-capable pathway -> None
    # (opening None prints a hint, open_fn not called)
```

- [ ] **Step 2:** Run `python -m unittest tests.test_menu -v` → FAIL (module missing).
- [ ] **Step 3:** Implement `menu.py`: header line with commands (`N open · d N done · f filter · q quit`), numbered render with per-service latest state ("not started" when no row), filter variable cycling all→todo→done, identity line (name/email) printed after opening, done-tick mapping exactly as tested, `except (EOFError, KeyboardInterrupt): return 0` around the loop. No email code paths.
- [ ] **Step 4:** Run `python -m unittest tests.test_menu -v` → PASS; then full suite → 155 + new, all OK.
- [ ] **Step 5:** Commit `git add privacy_reclaim/menu.py tests/test_menu.py && git commit -m "Add interactive Swedish checklist menu module"`

### Task 2: CLI default dispatch

**Files:**
- Modify: `privacy_reclaim/cli.py` (import `run_menu`; branch after profile load / db setup, before country validation)
- Test: `tests/test_cli.py` (append)

**Interfaces:**
- Consumes: `run_menu` (Task 1 signature), `load_registry("SE", registry_dir)`, existing `paths.registry_dir()`, `sys.stdin.isatty()`, `sys.stdout.isatty()`.
- Produces: zero-args behavior: `raw = sys.argv[1:] if argv is None else argv`; `if not raw:` → TTY+profile → `return run_menu(services, profile, db)`; non-TTY → existing exit-2 path; no profile → exit 1 "run --init first"; `RegistryError` → clean exit 1. Any non-empty argv → existing behavior byte-for-byte.

- [ ] **Step 1: Write failing tests**

```python
def test_zero_args_tty_enters_menu():
    # argv=[], isatty mocked True both streams, profile seeded,
    # patch privacy_reclaim.cli.run_menu -> assert called once, rc == 0

def test_zero_args_non_tty_exits_2():
    # argv=[], isatty False -> rc 2, run_menu NOT called, no input() blocking

def test_zero_args_no_profile_exits_1():
    # argv=[], TTY True, no profile -> rc 1, stderr mentions --init

def test_zero_args_corrupt_registry_exits_1():
    # invalid se.json in tmp registry_dir -> rc 1, no Traceback in stderr
```

- [ ] **Step 2:** Run `python -m unittest tests.test_cli -v` → new tests FAIL.
- [ ] **Step 3:** Implement the branch (placement: inside the existing `try:` after `profile = load_profile(...)`, before `if args.init:`; non-TTY falls through to the existing no-country exit-2 path).
- [ ] **Step 4:** `python -m unittest tests.test_cli -v` → PASS; full suite → all OK (155 existing unchanged).
- [ ] **Step 5:** Commit `git add privacy_reclaim/cli.py tests/test_cli.py && git commit -m "Make interactive Swedish menu the zero-args default"`

### Task 3: Bootstrap + README

**Files:**
- Create: `run.py` (repo root)
- Modify: `README.md` (quickstart: no-args default + two one-liners + trust note; nothing else)
- Test: `tests/test_run.py`

**Interfaces:**
- Consumes: `privacy_reclaim.cli.main([])` (Task 2 zero-args path).
- Produces: `TARBALL_URL = "https://github.com/moekaadi/privacy-reclaim/archive/refs/heads/main.tar.gz"`; `cache_dir() -> Path` (`PRIVACY_RECLAIM_CACHE` env override, default `~/.cache/privacy-reclaim`); `fetch_and_extract(url: str = TARBALL_URL, dest: Path | None = None, urlopen=urllib.request.urlopen) -> Path` (returns extracted repo root); `main() -> int`.

- [ ] **Step 1: Write failing tests** (tarballs built in memory with `tarfile`/`io.BytesIO`; `urlopen` injected; socket safety net applies)

```python
def test_fetch_and_extract_returns_repo_root():
    # fake tarball with top dir privacy-reclaim-main/ containing marker file
    # -> returned path exists, marker readable, second call replaces cleanly

def test_unsafe_members_rejected():
    # members "../evil", "/abs/evil", symlink member -> raises, nothing written
    # outside dest (assert dest parent untouched)

def test_download_failure_clean_error():
    # urlopen raises OSError -> main() rc 1, non-PII stderr, no usable partial dir

def test_main_launches_menu_in_process():
    # patch fetch_and_extract + privacy_reclaim.cli.main -> main() calls cli.main([])
```

- [ ] **Step 2:** Run `python -m unittest tests.test_run -v` → FAIL.
- [ ] **Step 3:** Implement `run.py`: download to memory (default HTTPS cert validation), extract via `tarfile` `filter="data"` when available else manual member checks (reject absolute/`..`/links/non-file-dir), extract to a fresh subdir then replace previous copy; `main()` prints each step, inserts repo root at `sys.path[0]`, imports `privacy_reclaim.cli`, returns `cli.main([])`; failures → clean stderr + rc 1. `if __name__ == "__main__": sys.exit(main())`.
- [ ] **Step 4:** README quickstart additions (exact copy):

```
Linux/macOS: curl -fsSL https://raw.githubusercontent.com/moekaadi/privacy-reclaim/main/run.py | python3 -
Windows:     python -c "import urllib.request as u;exec(u.urlopen('https://raw.githubusercontent.com/moekaadi/privacy-reclaim/main/run.py').read())"
```

Plus: running with no arguments opens the interactive Swedish menu; trust note (piping runs repo code over HTTPS; auditable `run.py`); requires `main` pushed.
- [ ] **Step 5:** `python -m unittest tests.test_run -v` → PASS; full suite → all OK.
- [ ] **Step 6:** Commit `git add run.py tests/test_run.py README.md && git commit -m "Add one-line bootstrap and document interactive default"`
