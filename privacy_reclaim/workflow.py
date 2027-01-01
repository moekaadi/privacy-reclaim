"""Request planning, preview and sequential execution."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional
import time

from .registry import Service, Pathway, dedup_key
from .profile import Profile
from .state import StateDB
from .mailer import SmtpConfig, SendResult, build_message, send_message
from .templates import choose_language, render_request
from .manual import supported, render_guide


MAX_PER_RUN = 5
MAX_PER_DAY = 5
MIN_INTERVAL_SECONDS = 60


@dataclass
class PlannedRequest:
    service: Service
    pathway: Pathway
    kind: str  # "email" | "manual"
    skip_reason: Optional[str] = None  # "duplicate", "inactive", "daily_limit", "run_limit"


def _primary_pathway(service: Service) -> tuple[Pathway | None, str]:
    """Pick the ONE primary pathway per D9.

    Verified email wins; otherwise the first manual-capable pathway in registry
    order. Unverified email pathways are manual-only (never email) and only
    become the primary when no verified email exists.
    """
    verified_email = [
        pw for pw in service.pathways if pw.type == "email" and pw.verified
    ]
    if verified_email:
        return verified_email[0], "email"
    manual_pathways = [pw for pw in service.pathways if supported(pw)]
    if manual_pathways:
        return manual_pathways[0], "manual"
    return None, "manual"


def plan_requests(
    services: list[Service], p: Profile, db: StateDB, limit: int
) -> list[PlannedRequest]:
    """Plan one primary request per active service, applying dedup and limits."""
    planned: list[PlannedRequest] = []

    effective_limit = min(limit, MAX_PER_RUN)
    email_planned_count = 0
    seen_dedup_keys: set[str] = set()

    for service in services:
        primary, kind = _primary_pathway(service)
        if primary is None:
            continue

        if service.status != "active":
            planned.append(PlannedRequest(service, primary, kind, "inactive"))
            continue

        dkey = dedup_key(primary)
        duplicate = (
            dkey in seen_dedup_keys
            or db.already_requested(p.profile_id, primary.endpoint, primary.type)
        )
        if duplicate:
            planned.append(PlannedRequest(service, primary, kind, "duplicate"))
            continue

        if kind == "email":
            if db.sends_today() + email_planned_count >= MAX_PER_DAY:
                planned.append(PlannedRequest(service, primary, kind, "daily_limit"))
                continue
            if email_planned_count >= effective_limit:
                planned.append(PlannedRequest(service, primary, kind, "run_limit"))
                continue
            email_planned_count += 1

        planned.append(PlannedRequest(service, primary, kind, None))
        seen_dedup_keys.add(dkey)

    return planned


def preview(planned: list[PlannedRequest], p: Profile, lang_override: str) -> str:
    """Render a preview of planned requests (recipients + bodies + guides)."""
    lines: list[str] = []

    for plan in planned:
        if plan.skip_reason:
            continue

        lines.append(f"=== {plan.service.display_name} ({plan.service.id}) ===")
        lang = choose_language(plan.service, lang_override)

        if plan.kind == "email":
            subject, body = render_request(plan.service, plan.pathway, p, lang)
            lines.append(f"To: {plan.pathway.endpoint}")
            lines.append(f"Subject: {subject}")
            lines.append("Body:")
            lines.append(body)
        else:
            lines.append(render_guide(plan.service, plan.pathway, lang))

        alternatives = [
            pw for pw in plan.service.pathways if pw.id != plan.pathway.id
        ]
        if alternatives:
            lines.append("Alternatives (optional, not auto-planned):")
            for alt in alternatives:
                lines.append(f"- (alternative) {alt.type} — {alt.endpoint}")

        lines.append("")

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
    result_counts = {"sent": 0, "failed": 0, "delivery_uncertain": 0}
    consecutive_failures = 0

    for plan in planned:
        if plan.kind != "email" or plan.skip_reason:
            continue

        seconds_since = db.seconds_since_last_send()
        if seconds_since < MIN_INTERVAL_SECONDS:
            sleep_fn(MIN_INTERVAL_SECONDS - seconds_since)

        row_id = db.record_request(
            p.profile_id,
            plan.service.id,
            plan.service.country,
            plan.pathway.type,
            plan.pathway.endpoint,
            state="pending",
        )
        db.transition(row_id, "sending")

        lang = choose_language(plan.service, lang_override)
        subject, body = render_request(plan.service, plan.pathway, p, lang)
        message = build_message(p, plan.pathway.endpoint, subject, body)
        send_result = send_message(config, password, message)

        if send_result.status == "sent":
            db.transition(row_id, "sent")
            db.record_send()
            result_counts["sent"] += 1
            consecutive_failures = 0
        elif send_result.status == "delivery_uncertain":
            db.transition(row_id, "delivery_uncertain")
            db.record_send()
            result_counts["delivery_uncertain"] += 1
            consecutive_failures = 0
        else:
            db.transition(row_id, "failed", send_result.detail)
            result_counts["failed"] += 1
            consecutive_failures += 1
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
            state="manual_required",
        )