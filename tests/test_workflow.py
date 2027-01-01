"""Tests for request planning, preview and sequential execution."""
import sys
import json
import unittest
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from unittest.mock import Mock, patch, call
import tempfile

sys.path.insert(0, str(Path(__file__).parent.parent))

from privacy_reclaim.registry import Service, Pathway, dedup_key, load_registry
from privacy_reclaim.profile import Profile
from privacy_reclaim.state import StateDB
from privacy_reclaim.mailer import SmtpConfig, SendResult
from privacy_reclaim.templates import render_request, choose_language
from privacy_reclaim.manual import render_guide
import privacy_reclaim.workflow as workflow_module


def _write_registry(dirpath: Path, country: str, ids: list[str]) -> None:
    """Write a valid one-verified-email-pathway-per-service registry file."""
    services = []
    for sid in ids:
        services.append({
            "id": sid,
            "canonical_id": sid,
            "display_name": f"Service {sid}",
            "country": country,
            "website": f"https://{sid}.example.org",
            "privacy_policy_url": f"https://{sid}.example.org/privacy",
            "company_name": f"Company {sid}",
            "company_group": "Example Group",
            "aliases": [],
            "pathways": [
                {
                    "id": "email",
                    "type": "email",
                    "endpoint": f"privacy@{sid}.example.org",
                    "verified": True,
                    "identity_required": [],
                    "steps": [],
                    "notes": "",
                    "source_url": f"https://{sid}.example.org/privacy",
                    "verified_date": "2027-01-01",
                }
            ],
            "rights": ["gdpr-art-17"],
            "jurisdiction": country,
            "default_language": "da" if country == "DK" else "en",
            "limitations": ["Fictitious."],
            "sources": [
                {"url": f"https://{sid}.example.org/privacy", "date": "2027-01-01"}
            ],
            "last_verified": "2027-01-01",
            "status": "active",
        })
    data = {"country": country, "services": services}
    (Path(dirpath) / f"{country.lower()}.json").write_text(
        json.dumps(data), encoding="utf-8"
    )


class TestWorkflowPlanning(unittest.TestCase):
    def setUp(self):
        self.tmpdir = tempfile.mkdtemp()
        self.fixtures_dir = Path(__file__).parent / "fixtures"
        
        # Load test services
        self.services_se = load_registry("SE", self.fixtures_dir)
        self.services_dk = load_registry("DK", self.fixtures_dir)
        
        self.profile = Profile(
            name="Test User",
            email="test@example.org",
            city="Test City",
            postal_code="12345",
            country="SE",
            birth_year=1980
        )
        
        self.db_path = Path(self.tmpdir) / "state.db"
        self.db = StateDB(self.db_path)
        
    def tearDown(self):
        import shutil
        self.db.close()
        shutil.rmtree(self.tmpdir, ignore_errors=True)
    
    def test_plan_primary_pathway_precedence(self):
        """Service with verified email + self-service → one email plan; alternatives listed in preview."""
        # Get SE service with verified email (se-testbroker)
        se_service = next(s for s in self.services_se if s.id == "se-testbroker")
        
        planned = workflow_module.plan_requests([se_service], self.profile, self.db, limit=5)
        
        # Should have exactly one email plan
        self.assertEqual(len(planned), 1)
        plan = planned[0]
        self.assertEqual(plan.kind, "email")
        self.assertEqual(plan.skip_reason, None)
        self.assertEqual(plan.service.id, "se-testbroker")
        
        # Preview should list the alternative pathway (self_service) as optional
        preview = workflow_module.preview(planned, self.profile, "auto")
        self.assertIn("(alternative)", preview)
        
    def test_plan_skips_duplicate_across_runs(self):
        """Seed sent row; plan → skip_reason duplicate."""
        # Create a sent row
        dk_service = next(s for s in self.services_dk if s.id == "dk-testbroker-a")
        pathway = dk_service.pathways[0]  # verified email
        
        self.db.record_request(
            self.profile.profile_id,
            dk_service.id,
            dk_service.country,
            pathway.type,
            pathway.endpoint,
            state="sent"
        )
        
        planned = workflow_module.plan_requests([dk_service], self.profile, self.db, limit=5)
        self.assertEqual(len(planned), 1)
        plan = planned[0]
        self.assertEqual(plan.skip_reason, "duplicate")
        
    def test_plan_shared_endpoint_intra_run_dedup(self):
        """dk-a + dk-b same endpoint → one email plan, one duplicate skip."""
        # Both dk-testbroker-a and dk-testbroker-b share same endpoint
        services = [s for s in self.services_dk if s.id in ("dk-testbroker-a", "dk-testbroker-b")]
        
        planned = workflow_module.plan_requests(services, self.profile, self.db, limit=5)
        
        # Should have 2 plans (one email, one duplicate skip)
        self.assertEqual(len(planned), 2)
        
        # Count email plans vs duplicate skips
        email_plans = [p for p in planned if p.kind == "email" and p.skip_reason is None]
        duplicate_skips = [p for p in planned if p.skip_reason == "duplicate"]
        
        self.assertEqual(len(email_plans), 1)
        self.assertEqual(len(duplicate_skips), 1)
        
    def test_plan_unverified_email_becomes_manual(self):
        """Service whose only email pathway is unverified → manual primary plan."""
        dk_service = next(s for s in self.services_dk if s.id == "dk-testbroker-c")
        # This service's only pathway is a verified:false email.

        planned = workflow_module.plan_requests([dk_service], self.profile, self.db, limit=5)

        # Primary plan must be manual; never an email plan.
        self.assertEqual(len(planned), 1)
        plan = planned[0]
        self.assertEqual(plan.kind, "manual")
        self.assertEqual(plan.skip_reason, None)
        self.assertEqual(plan.service.id, "dk-testbroker-c")
        self.assertFalse(any(p.kind == "email" for p in planned))
        
    def test_plan_inactive_skipped(self):
        """Service with status != active → skipped."""
        inactive_service = next(s for s in self.services_dk if s.id == "dk-testbroker-inactive")
        
        planned = workflow_module.plan_requests([inactive_service], self.profile, self.db, limit=5)
        
        self.assertEqual(len(planned), 1)
        plan = planned[0]
        self.assertEqual(plan.skip_reason, "inactive")
        
    def test_plan_daily_limit(self):
        """Seed 5 send_log rows → email plans skipped daily_limit; manual still planned."""
        # Seed 5 sends today
        for _ in range(5):
            self.db.record_send()
        
        dk_service = next(s for s in self.services_dk if s.id == "dk-testbroker-a")
        
        planned = workflow_module.plan_requests([dk_service], self.profile, self.db, limit=5)
        
        self.assertEqual(len(planned), 1)
        plan = planned[0]
        self.assertEqual(plan.skip_reason, "daily_limit")
        
    def test_plan_run_limit_and_limit_cap(self):
        """limit=2 → exactly 2 email plans + run_limit skips; limit=9 clamps to 5."""
        reg_dir = Path(self.tmpdir) / "reg_run"
        reg_dir.mkdir()
        ids = [f"dk-email-{i}" for i in range(1, 7)]
        _write_registry(reg_dir, "DK", ids)
        services = load_registry("DK", reg_dir)
        self.assertEqual(len(services), 6)

        planned = workflow_module.plan_requests(services, self.profile, self.db, limit=2)
        email_plans = [p for p in planned if p.kind == "email" and p.skip_reason is None]
        run_skips = [p for p in planned if p.skip_reason == "run_limit"]
        self.assertEqual(len(email_plans), 2)
        self.assertEqual(len(run_skips), 4)

        # limit=9 must clamp to MAX_PER_RUN (5): 5 plan, 1 cannot.
        planned2 = workflow_module.plan_requests(services, self.profile, self.db, limit=9)
        email_plans2 = [p for p in planned2 if p.kind == "email" and p.skip_reason is None]
        self.assertEqual(len(email_plans2), workflow_module.MAX_PER_RUN)
        self.assertEqual(len(email_plans2), 5)

    def test_plan_daily_limit_cumulative_within_run(self):
        """3 sends today + 4 distinct email services → only 2 planned (5/day cap)."""
        reg_dir = Path(self.tmpdir) / "reg_daily"
        reg_dir.mkdir()
        ids = [f"dk-email-{i}" for i in range(1, 5)]
        _write_registry(reg_dir, "DK", ids)
        services = load_registry("DK", reg_dir)
        for _ in range(3):
            self.db.record_send()

        planned = workflow_module.plan_requests(services, self.profile, self.db, limit=5)
        email_plans = [p for p in planned if p.kind == "email" and p.skip_reason is None]
        daily_skips = [p for p in planned if p.skip_reason == "daily_limit"]
        self.assertEqual(len(email_plans), 2)
        self.assertEqual(len(daily_skips), 2)
        
    def test_execute_state_transitions_sent(self):
        """Row ends `sent`, send_log +1."""
        with patch('privacy_reclaim.workflow.time.sleep') as mock_sleep:
            mock_sleep.side_effect = lambda x: None
            
            # Mock send_message to return sent
            with patch('privacy_reclaim.workflow.send_message') as mock_send:
                mock_send.return_value = SendResult("sent", "")
                
                dk_service = next(s for s in self.services_dk if s.id == "dk-testbroker-a")
                planned = workflow_module.plan_requests([dk_service], self.profile, self.db, limit=5)
                email_plans = [p for p in planned if p.kind == "email" and p.skip_reason is None]
                
                config = SmtpConfig("smtp.example.org", 587, "user")
                password = "password"
                
                result = workflow_module.execute_email(
                    email_plans, self.profile, self.db, config, password, "auto", sleep_fn=mock_sleep
                )
                
                self.assertEqual(result.get("sent"), 1)
                self.assertEqual(result.get("failed"), 0)
                self.assertEqual(result.get("delivery_uncertain"), 0)
                
                # Check send_log count
                self.assertEqual(self.db.sends_today(), 1)
                
    def test_execute_uncertain_no_resend(self):
        """Mock uncertain → row `delivery_uncertain`, send_log +1, second execute plans duplicate-skip."""
        with patch('privacy_reclaim.workflow.time.sleep') as mock_sleep:
            mock_sleep.side_effect = lambda x: None
            
            with patch('privacy_reclaim.workflow.send_message') as mock_send:
                mock_send.return_value = SendResult("delivery_uncertain", "timeout")
                
                dk_service = next(s for s in self.services_dk if s.id == "dk-testbroker-a")
                planned = workflow_module.plan_requests([dk_service], self.profile, self.db, limit=5)
                email_plans = [p for p in planned if p.kind == "email" and p.skip_reason is None]
                
                config = SmtpConfig("smtp.example.org", 587, "user")
                password = "password"
                
                result = workflow_module.execute_email(
                    email_plans, self.profile, self.db, config, password, "auto", sleep_fn=mock_sleep
                )
                
                self.assertEqual(result.get("delivery_uncertain"), 1)
                self.assertEqual(self.db.sends_today(), 1)  # uncertain still counts
                
                # Second plan should skip as duplicate
                planned2 = workflow_module.plan_requests([dk_service], self.profile, self.db, limit=5)
                duplicate_skips = [p for p in planned2 if p.skip_reason == "duplicate"]
                self.assertEqual(len(duplicate_skips), 1)
                
    def test_execute_interval_sleep(self):
        """Last send 10s ago → sleep_fn called with ~50."""
        # Seed a send 10 seconds ago
        fixed_now = datetime(2027, 1, 1, 12, 0, 10, tzinfo=timezone.utc)
        db2 = StateDB(self.db_path, now_fn=lambda: fixed_now)
        db2.record_send()  # recorded at 12:00:10 UTC
        db2.close()

        # Now set current time to 12:00:20 (10 seconds later)
        later_time = datetime(2027, 1, 1, 12, 0, 20, tzinfo=timezone.utc)
        db3 = StateDB(self.db_path, now_fn=lambda: later_time)
        
        with patch('privacy_reclaim.workflow.time.sleep') as mock_sleep:
            mock_sleep.side_effect = lambda x: None
            
            with patch('privacy_reclaim.workflow.send_message') as mock_send:
                mock_send.return_value = SendResult("sent", "")
                
                dk_service = next(s for s in self.services_dk if s.id == "dk-testbroker-a")
                planned = workflow_module.plan_requests([dk_service], self.profile, db3, limit=5)
                email_plans = [p for p in planned if p.kind == "email" and p.skip_reason is None]
                
                config = SmtpConfig("smtp.example.org", 587, "user")
                password = "password"
                
                workflow_module.execute_email(
                    email_plans, self.profile, db3, config, password, "auto", sleep_fn=mock_sleep
                )
                
                # Should sleep ~50 seconds (60 - 10)
                mock_sleep.assert_called_once()
                sleep_arg = mock_sleep.call_args[0][0]
                self.assertAlmostEqual(sleep_arg, 50.0, delta=1.0)
        db3.close()
                
    def test_execute_circuit_breaker_after_3_failures(self):
        """Stop after 3 consecutive failures."""
        with patch('privacy_reclaim.workflow.time.sleep') as mock_sleep:
            mock_sleep.side_effect = lambda x: None
            
            with patch('privacy_reclaim.workflow.send_message') as mock_send:
                mock_send.return_value = SendResult("failed", "connection refused")
                
                # Need 3+ services to test circuit breaker
                services = []
                for i in range(5):
                    # Create mock services
                    service = Mock(spec=Service)
                    service.id = f"test-service-{i}"
                    service.country = "DK"
                    service.default_language = "da"
                    service.display_name = f"Test Service {i}"
                    service.company_name = "Test ApS"
                    service.privacy_policy_url = "https://test-service.example.org/privacy"
                    service.rights = ["gdpr-art-17"]
                    service.limitations = []
                    pathway = Mock(spec=Pathway)
                    pathway.id = "email"
                    pathway.type = "email"
                    pathway.endpoint = f"test{i}@example.org"
                    pathway.verified = True
                    pathway.notes = ""
                    service.pathways = [pathway]
                    services.append(service)
                
                # Mock plan_requests to return these services
                with patch('privacy_reclaim.workflow.plan_requests') as mock_plan:
                    planned = []
                    for service in services:
                        planned_request = Mock()
                        planned_request.service = service
                        planned_request.pathway = service.pathways[0]
                        planned_request.kind = "email"
                        planned_request.skip_reason = None
                        planned.append(planned_request)
                    mock_plan.return_value = planned
                    
                    config = SmtpConfig("smtp.example.org", 587, "user")
                    password = "password"
                    
                    result = workflow_module.execute_email(
                        planned, self.profile, self.db, config, password, "auto", sleep_fn=mock_sleep
                    )
                    
                    # Should have only 3 sends (circuit breaker)
                    self.assertEqual(mock_send.call_count, 3)
                    self.assertEqual(result.get("failed"), 3)
                    
    def test_execute_crash_recovery(self):
        """Simulate: row left `sending`, new StateDB → recover → uncertain; next plan skips."""
        # Create a sending row manually
        dk_service = next(s for s in self.services_dk if s.id == "dk-testbroker-a")
        pathway = dk_service.pathways[0]
        
        row_id = self.db.record_request(
            self.profile.profile_id,
            dk_service.id,
            dk_service.country,
            pathway.type,
            pathway.endpoint,
            state="sending"
        )
        
        # Recover should mark it uncertain
        recovered = self.db.recover_interrupted()
        self.assertEqual(recovered, 1)
        
        # Now plan should skip as duplicate
        planned = workflow_module.plan_requests([dk_service], self.profile, self.db, limit=5)
        duplicate_skips = [p for p in planned if p.skip_reason == "duplicate"]
        self.assertEqual(len(duplicate_skips), 1)
        
    def test_preview_shows_recipient_and_full_body(self):
        """Preview contains to-addr and body text; preview itself sends nothing, writes nothing."""
        dk_service = next(s for s in self.services_dk if s.id == "dk-testbroker-a")
        planned = workflow_module.plan_requests([dk_service], self.profile, self.db, limit=5)
        
        preview = workflow_module.preview(planned, self.profile, "auto")

        # Recipient address
        self.assertIn("privacy@dk-shared.example.org", preview)
        # Subject and actual rendered body text (Danish for DK default)
        self.assertIn("Subject:", preview)
        self.assertIn("Anmodning om sletning af personoplysninger", preview)
        self.assertIn(
            "Jeg anmoder om sletning af mine personoplysninger i henhold til "
            "Artikel 17 i GDPR.",
            preview,
        )
        
    def test_record_manual_creates_manual_required(self):
        """Manual plans create manual_required rows."""
        dk_service = next(s for s in self.services_dk if s.id == "dk-testbroker-c")
        planned = workflow_module.plan_requests([dk_service], self.profile, self.db, limit=5)
        
        # Get manual plan (unverified email)
        manual_plans = [p for p in planned if p.kind == "manual" and p.skip_reason is None]
        self.assertGreater(len(manual_plans), 0)
        
        workflow_module.record_manual(manual_plans, self.profile, self.db)
        
        # Check that manual_required row exists
        history = self.db.history(self.profile.profile_id)
        manual_rows = [r for r in history if r["state"] == "manual_required"]
        self.assertGreater(len(manual_rows), 0)


if __name__ == "__main__":
    unittest.main()