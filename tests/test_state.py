"""Tests for SQLite state: history, state machine, dedup, rate limits, recovery."""

from __future__ import annotations

import datetime
import os
import stat
import tempfile
import unittest
from pathlib import Path

from privacy_reclaim.registry import dedup_key, load_registry
from privacy_reclaim.state import (
    BLOCKING_STATES,
    REQUEST_STATES,
    StateDB,
    StateError,
)

FIXTURES = Path(__file__).resolve().parent / "fixtures"
PROFILE_A = "a" * 16
PROFILE_B = "b" * 16


class StateTestBase(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.db_path = Path(self._tmp.name) / "state.db"
        self.db = StateDB(self.db_path)
        self.addCleanup(self._close_db, self.db)

    def _close_db(self, db: StateDB) -> None:
        try:
            db.close()
        except Exception:
            pass

    def _reopen(self) -> StateDB:
        self.db.close()
        self.db = StateDB(self.db_path)
        return self.db

    def _record(
        self,
        *,
        profile_id: str = PROFILE_A,
        service_id: str = "se-testbroker",
        endpoint: str = "gdpr@se-testbroker.example.org",
        request_type: str = "email",
        state: str = "pending",
    ) -> int:
        return self.db.record_request(
            profile_id=profile_id,
            service_id=service_id,
            country="SE",
            request_type=request_type,
            endpoint=endpoint,
            state=state,
        )

    def _state_of(self, row_id: int) -> str:
        rows = [row for row in self.db.history() if row["id"] == row_id]
        self.assertEqual(len(rows), 1)
        return rows[0]["state"]


class DedupTests(StateTestBase):
    def test_dedup_blocks_sent(self) -> None:
        row_id = self._record()
        self.db.transition(row_id, "sending")
        self.db.transition(row_id, "sent")
        self.assertTrue(
            self.db.already_requested(
                PROFILE_A, "gdpr@se-testbroker.example.org", "email"
            )
        )

    def test_dedup_blocks_uncertain(self) -> None:
        row_id = self._record()
        self.db.transition(row_id, "sending")
        self.db.transition(row_id, "delivery_uncertain")
        self.assertTrue(
            self.db.already_requested(
                PROFILE_A, "gdpr@se-testbroker.example.org", "email"
            )
        )

    def test_dedup_allows_retry_after_failed(self) -> None:
        row_id = self._record()
        self.db.transition(row_id, "sending")
        self.db.transition(row_id, "failed", error_code="auth")
        self.assertFalse(
            self.db.already_requested(
                PROFILE_A, "gdpr@se-testbroker.example.org", "email"
            )
        )

    def test_dedup_shared_endpoint_across_services(self) -> None:
        services = {s.id: s for s in load_registry("DK", FIXTURES)}
        svc_a = services["dk-testbroker-a"]
        svc_b = services["dk-testbroker-b"]
        endpoint_a = svc_a.pathways[0].endpoint
        endpoint_b = svc_b.pathways[0].endpoint
        self.assertEqual(
            dedup_key(svc_a.pathways[0]), dedup_key(svc_b.pathways[0])
        )

        row_id = self.db.record_request(
            profile_id=PROFILE_A,
            service_id=svc_a.id,
            country="DK",
            request_type="email",
            endpoint=endpoint_a,
        )
        self.db.transition(row_id, "sending")
        self.db.transition(row_id, "sent")

        self.assertTrue(
            self.db.already_requested(PROFILE_A, endpoint_b, "email")
        )
        self.assertTrue(
            self.db.already_requested(
                PROFILE_A, f"  {endpoint_b.upper()}  ", "email"
            )
        )

    def test_dedup_scoped_to_profile(self) -> None:
        row_id = self._record()
        self.db.transition(row_id, "sending")
        self.db.transition(row_id, "sent")
        self.assertFalse(
            self.db.already_requested(
                PROFILE_B, "gdpr@se-testbroker.example.org", "email"
            )
        )


class StateMachineTests(StateTestBase):
    def test_state_machine_legal_and_illegal(self) -> None:
        # legal: pending -> sending -> sent -> removal_confirmed
        row_id = self._record()
        self.db.transition(row_id, "sending")
        self.assertEqual(self._state_of(row_id), "sending")
        self.db.transition(row_id, "sent")
        self.assertEqual(self._state_of(row_id), "sent")
        self.db.transition(row_id, "removal_confirmed")
        self.assertEqual(self._state_of(row_id), "removal_confirmed")

        # illegal: pending -> sent
        pending_id = self._record(service_id="se-other")
        with self.assertRaises(StateError):
            self.db.transition(pending_id, "sent")
        self.assertEqual(self._state_of(pending_id), "pending")

        # illegal: removal_confirmed -> anything
        with self.assertRaises(StateError):
            self.db.transition(row_id, "sending")

        # illegal: failed -> sent (retry must go via sending)
        failed_id = self._record(service_id="se-third")
        self.db.transition(failed_id, "failed")
        with self.assertRaises(StateError):
            self.db.transition(failed_id, "sent")
        self.db.transition(failed_id, "sending")
        self.assertEqual(self._state_of(failed_id), "sending")

        # legal: manual flow
        manual_id = self._record(service_id="se-manual", state="manual_required")
        self.db.transition(manual_id, "manual_done")
        self.db.transition(manual_id, "removal_confirmed")
        self.assertEqual(self._state_of(manual_id), "removal_confirmed")

        # unknown state / unknown row
        with self.assertRaises(StateError):
            self.db.transition(failed_id, "bogus")
        with self.assertRaises(StateError):
            self.db.transition(999999, "sent")

    def test_delivery_uncertain_transition_only_via_resolve(self) -> None:
        row_id = self._record()
        self.db.transition(row_id, "sending")
        self.db.transition(row_id, "delivery_uncertain")
        with self.assertRaises(StateError):
            self.db.transition(row_id, "sent")
        with self.assertRaises(StateError):
            self.db.transition(row_id, "failed")
        self.assertEqual(self._state_of(row_id), "delivery_uncertain")
        # resolve_uncertain still performs the transition.
        self.assertEqual(
            self.db.resolve_uncertain(PROFILE_A, "se-testbroker", "sent"), 1
        )
        self.assertEqual(self._state_of(row_id), "sent")


class RecoveryTests(StateTestBase):
    def test_recovery_marks_sending_uncertain(self) -> None:
        row_id = self._record()
        self.db.transition(row_id, "sending")
        self.db = self._reopen()
        self.assertEqual(self.db.recover_interrupted(), 1)
        self.assertEqual(self._state_of(row_id), "delivery_uncertain")
        # Idempotent: nothing left in sending.
        self.assertEqual(self.db.recover_interrupted(), 0)


class RateLimitTests(StateTestBase):
    def test_rate_limit_daily_persists(self) -> None:
        for _ in range(5):
            self.db.record_send()
        self.db = self._reopen()
        self.assertEqual(self.db.sends_today(), 5)

    def test_interval_from_persisted_timestamp(self) -> None:
        base = datetime.datetime(2027, 1, 1, 12, 0, 0)
        clock = {"now": base}
        self.db.close()
        self.db = StateDB(self.db_path, now_fn=lambda: clock["now"])
        self.assertEqual(self.db.seconds_since_last_send(), float("inf"))
        self.db.record_send()
        self.assertEqual(self.db.seconds_since_last_send(), 0.0)
        self.db = self._reopen()
        self.db.now_fn = lambda: clock["now"]
        clock["now"] = base + datetime.timedelta(seconds=42)
        elapsed = self.db.seconds_since_last_send()
        self.assertAlmostEqual(elapsed, 42.0, places=6)

    def test_daily_limit_local_day_boundary(self) -> None:
        local_tz = datetime.datetime.now().astimezone().tzinfo
        today = datetime.datetime.now(local_tz).date()
        yesterday = today - datetime.timedelta(days=1)
        prev_send = datetime.datetime.combine(
            yesterday, datetime.time(23, 50), tzinfo=local_tz
        )
        midnight_send = datetime.datetime.combine(
            today, datetime.time(0, 5), tzinfo=local_tz
        )
        check_now = datetime.datetime.combine(
            today, datetime.time(0, 10), tzinfo=local_tz
        )

        self.db.now_fn = lambda: prev_send
        self.db.record_send()
        self.db.now_fn = lambda: midnight_send
        self.db.record_send()
        self.db.now_fn = lambda: check_now
        self.assertEqual(self.db.sends_today(), 1)


class StatusFlowTests(StateTestBase):
    def test_manual_and_confirm_flow(self) -> None:
        row_id = self._record(state="manual_required")
        self.assertEqual(self.db.complete_manual(PROFILE_A, "se-testbroker"), 1)
        self.assertEqual(self._state_of(row_id), "manual_done")
        self.assertEqual(self.db.confirm_removal(PROFILE_A, "se-testbroker"), 1)
        self.assertEqual(self._state_of(row_id), "removal_confirmed")
        self.assertEqual(self.db.complete_manual(PROFILE_A, "se-testbroker"), 0)

    def test_mark_sent_moves_opened_rows_only(self) -> None:
        opened_id = self._record(
            service_id="svc-opened", state="opened"
        )
        other_id = self._record(
            service_id="svc-opened",
            endpoint="gdpr@other.example.org",
            state="pending",
        )
        self.assertIn("opened", REQUEST_STATES)
        self.assertNotIn("opened", BLOCKING_STATES)
        self.assertEqual(self.db.mark_sent(PROFILE_A, "svc-opened"), 1)
        self.assertEqual(self._state_of(opened_id), "sent")
        self.assertEqual(self._state_of(other_id), "pending")
        self.assertEqual(self.db.mark_sent(PROFILE_A, "svc-opened"), 0)
        self.assertEqual(self.db.mark_sent(PROFILE_A, "missing"), 0)

    def test_opened_rows_do_not_block_duplicates(self) -> None:
        self._record(
            service_id="svc-opened",
            endpoint="gdpr@opened.example.org",
            state="opened",
        )
        self.assertFalse(
            self.db.already_requested(
                PROFILE_A, "gdpr@opened.example.org", "email"
            )
        )

    def test_transition_opened_to_sent_is_legal(self) -> None:
        row_id = self._record(state="opened")
        self.db.transition(row_id, "sent")
        self.assertEqual(self._state_of(row_id), "sent")

    def test_resolve_uncertain_only_from_uncertain(self) -> None:
        sent_id = self._record(service_id="se-sent")
        self.db.transition(sent_id, "sending")
        self.db.transition(sent_id, "sent")

        uncertain_id = self._record(service_id="se-sent")
        self.db.transition(uncertain_id, "sending")
        self.db.transition(uncertain_id, "delivery_uncertain")
        uncertain_id_2 = self._record(service_id="se-sent")
        self.db.transition(uncertain_id_2, "sending")
        self.db.transition(uncertain_id_2, "delivery_uncertain")

        # D10: all eligible (delivery_uncertain) rows of the service resolve.
        self.assertEqual(
            self.db.resolve_uncertain(PROFILE_A, "se-sent", "sent"), 2
        )
        self.assertEqual(self._state_of(uncertain_id), "sent")
        self.assertEqual(self._state_of(uncertain_id_2), "sent")
        self.assertEqual(self._state_of(sent_id), "sent")
        with self.assertRaises(StateError):
            self.db.resolve_uncertain(PROFILE_A, "se-sent", "bogus")

    def test_status_commands_multi_row(self) -> None:
        failed_id = self._record(
            service_id="svc-multi", endpoint="gdpr@multi.example.org"
        )
        self.db.transition(failed_id, "sending")
        self.db.transition(failed_id, "failed")

        manual_id = self._record(
            service_id="svc-multi",
            endpoint="https://multi.example.org/remove",
            request_type="manual_form",
            state="manual_required",
        )

        # complete_manual only touches manual_required rows.
        self.assertEqual(self.db.complete_manual(PROFILE_A, "svc-multi"), 1)
        self.assertEqual(self._state_of(manual_id), "manual_done")
        self.assertEqual(self._state_of(failed_id), "failed")

        # Add a sent row for the same service; confirm_removal touches sent
        # and manual_done rows (but not failed).
        sent_id = self._record(
            service_id="svc-multi",
            endpoint="https://multi.example.org/form2",
            request_type="manual_form",
        )
        self.db.transition(sent_id, "sending")
        self.db.transition(sent_id, "sent")

        self.assertEqual(self.db.confirm_removal(PROFILE_A, "svc-multi"), 2)
        self.assertEqual(self._state_of(sent_id), "removal_confirmed")
        self.assertEqual(self._state_of(manual_id), "removal_confirmed")
        self.assertEqual(self._state_of(failed_id), "failed")

        # No eligible rows left -> 0.
        self.assertEqual(self.db.confirm_removal(PROFILE_A, "svc-multi"), 0)


class StorageTests(StateTestBase):
    def test_db_file_permissions(self) -> None:
        if os.name != "posix":
            self.skipTest("POSIX permissions only")
        mode = stat.S_IMODE(self.db_path.stat().st_mode)
        self.assertEqual(mode, 0o600)


if __name__ == "__main__":
    unittest.main()
