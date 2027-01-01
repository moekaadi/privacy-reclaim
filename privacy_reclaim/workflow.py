"""Request planning, preview and sequential execution."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional
import time

from .registry import Service, Pathway, dedup_key
from .profile import Profile
from .state import StateDB
from .mailer import SmtpConfig, SendResult, send_message
from .manual import supported


MAX_PER_RUN = 5
MAX_PER_DAY = 5
MIN_INTERVAL_SECONDS = 60


@dataclass
class PlannedRequest:
    service: Service
    pathway: Pathway
    kind: str  # "email" | "manual"
    skip_reason: Optional[str] = None  # "duplicate", "inactive", "daily_limit", "run_limit"


def plan_requests(services: list[Service], p: Profile, db: StateDB, limit: int) -> list[PlannedRequest]:
    """Plan which requests to make, applying dedup, limits and pathway precedence."""
    planned: list[PlannedRequest] = []
    
    # Cap limit at MAX_PER_RUN
    effective_limit = min(limit, MAX_PER_RUN)
    
    # Count email plans already added (for run limit)
    email_planned_count = 0
    
    # Track dedup within this run
    seen_dedup_keys: set[str] = set()
    
    for service in services:
        if service.status != "active":
            planned.append(PlannedRequest(
                service=service,
                pathway=service.pathways[0] if service.pathways else None,
                kind="email",  # placeholder
                skip_reason="inactive"
            ))
            continue
            
        # Find all pathways
        email_pathways = [pw for pw in service.pathways if pw.type == "email" and pw.verified]
        unverified_email_pathways = [pw for pw in service.pathways if pw.type == "email" and not pw.verified]
        manual_pathways = [pw for pw in service.pathways if supported(pw) and pw.type != "email"]
        
        # Process verified email pathways
        for pathway in email_pathways:
            dedup_key_val = dedup_key(pathway)
            
            if dedup_key_val in seen_dedup_keys:
                planned.append(PlannedRequest(
                    service=service,
                    pathway=pathway,
                    kind="email",
                    skip_reason="duplicate"
                ))
                continue
                
            if db.already_requested(p.profile_id, pathway.endpoint, pathway.type):
                planned.append(PlannedRequest(
                    service=service,
                    pathway=pathway,
                    kind="email",
                    skip_reason="duplicate"
                ))
                continue
                
            # Check limits
            if db.sends_today() >= MAX_PER_DAY:
                planned.append(PlannedRequest(
                    service=service,
                    pathway=pathway,
                    kind="email",
                    skip_reason="daily_limit"
                ))
                continue
                
            if email_planned_count >= effective_limit:
                planned.append(PlannedRequest(
                    service=service,
                    pathway=pathway,
                    kind="email",
                    skip_reason="run_limit"
                ))
                continue
                
            email_planned_count += 1
            planned.append(PlannedRequest(
                service=service,
                pathway=pathway,
                kind="email",
                skip_reason=None
            ))
            seen_dedup_keys.add(dedup_key_val)
        
        # Process unverified email pathways (become manual)
        for pathway in unverified_email_pathways:
            dedup_key_val = dedup_key(pathway)
            
            if dedup_key_val in seen_dedup_keys:
                planned.append(PlannedRequest(
                    service=service,
                    pathway=pathway,
                    kind="manual",
                    skip_reason="duplicate"
                ))
                continue
                
            if db.already_requested(p.profile_id, pathway.endpoint, pathway.type):
                planned.append(PlannedRequest(
                    service=service,
                    pathway=pathway,
                    kind="manual",
                    skip_reason="duplicate"
                ))
                continue
                
            planned.append(PlannedRequest(
                service=service,
                pathway=pathway,
                kind="manual",
                skip_reason=None
            ))
            seen_dedup_keys.add(dedup_key_val)
        
        # Process manual pathways (forms, self_service) - only if no email pathways
        if not email_pathways and not unverified_email_pathways and manual_pathways:
            pathway = manual_pathways[0]  # first manual pathway per D9
            dedup_key_val = dedup_key(pathway)
            
            if dedup_key_val in seen_dedup_keys:
                planned.append(PlannedRequest(
                    service=service,
                    pathway=pathway,
                    kind="manual",
                    skip_reason="duplicate"
                ))
                continue
                
            if db.already_requested(p.profile_id, pathway.endpoint, pathway.type):
                planned.append(PlannedRequest(
                    service=service,
                    pathway=pathway,
                    kind="manual",
                    skip_reason="duplicate"
                ))
                continue
                
            planned.append(PlannedRequest(
                service=service,
                pathway=pathway,
                kind="manual",
                skip_reason=None
            ))
            seen_dedup_keys.add(dedup_key_val)
    
    return planned


def preview(planned: list[PlannedRequest], p: Profile, lang_override: str) -> str:
    """Render a preview of all planned requests (recipients + bodies + guides)."""
    from .templates import choose_language, render_request
    from .manual import render_guide
    
    lines: list[str] = []
    
    for plan in planned:
        if plan.skip_reason:
            # Skip skipped plans in preview (they're just for tracking)
            continue
            
        lines.append(f"=== {plan.service.display_name} ({plan.service.id}) ===")
        
        if plan.kind == "email":
            # Email preview
            lang = choose_language(plan.service, lang_override)
            subject, body = render_request(plan.service, plan.pathway, p, lang)
            lines.append(f"To: {plan.pathway.endpoint}")
            lines.append(f"Subject: {subject}")
            lines.append("Body:")
            lines.append(body)
            lines.append("")
        else:
            # Manual guide
            lang = choose_language(plan.service, lang_override)
            guide = render_guide(plan.service, plan.pathway, lang)
            lines.append(guide)
            lines.append("")
    
    # Add alternative pathways that weren't planned
    # We need to find services and their alternative pathways
    # For now, just return the basic preview
    if not lines:
        return "No requests to preview."
    
    return "\n".join(lines)


def execute_email(
    planned: list[PlannedRequest],
    p: Profile,
    db: StateDB,
    config: SmtpConfig,
    password: str,
    lang_override: str,
    sleep_fn=time.sleep,
) -> dict:
    """Send email requests sequentially, respecting interval and circuit breaker."""
    from .templates import choose_language, render_request
    from .mailer import build_message, send_message
    
    result_counts = {"sent": 0, "failed": 0, "delivery_uncertain": 0}
    consecutive_failures = 0
    
    for plan in planned:
        # Only process email plans without skip_reason
        if plan.kind != "email" or plan.skip_reason:
            continue
            
        # Check interval
        seconds_since = db.seconds_since_last_send()
        if seconds_since < MIN_INTERVAL_SECONDS:
            sleep_seconds = MIN_INTERVAL_SECONDS - seconds_since
            sleep_fn(sleep_seconds)
        
        # Record request as pending
        row_id = db.record_request(
            p.profile_id,
            plan.service.id,
            plan.service.country,
            plan.pathway.type,
            plan.pathway.endpoint,
            state="pending"
        )
        
        # Transition to sending (committed before DATA)
        db.transition(row_id, "sending")
        
        # Build and send message
        lang = choose_language(plan.service, lang_override)
        subject, body = render_request(plan.service, plan.pathway, p, lang)
        message = build_message(p, plan.pathway.endpoint, subject, body)
        
        send_result = send_message(config, password, message)
        
        # Process result
        if send_result.status == "sent":
            db.transition(row_id, "sent")
            db.record_send()
            result_counts["sent"] += 1
            consecutive_failures = 0
        elif send_result.status == "delivery_uncertain":
            db.transition(row_id, "delivery_uncertain")
            db.record_send()  # uncertain still consumes daily slot
            result_counts["delivery_uncertain"] += 1
            consecutive_failures = 0
        else:  # failed
            db.transition(row_id, "failed", send_result.detail)
            result_counts["failed"] += 1
            consecutive_failures += 1
            
            # Circuit breaker after 3 consecutive failures
            if consecutive_failures >= 3:
                break
    
    return result_counts


def record_manual(planned: list[PlannedRequest], p: Profile, db: StateDB) -> None:
    """Record manual-required rows for planned manual pathways."""
    for plan in planned:
        if plan.kind != "manual" or plan.skip_reason:
            continue
            
        db.record_request(
            p.profile_id,
            plan.service.id,
            plan.service.country,
            plan.pathway.type,
            plan.pathway.endpoint,
            state="manual_required"
        )