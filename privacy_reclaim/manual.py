"""Guided manual removal workflows (forms, self-service, unverified email)."""

from __future__ import annotations

from .registry import Pathway, Service

MANUAL_PATHWAY_TYPES = ("manual_form", "self_service")

_LABELS = {
    "sv": {
        "title": "Guide för manuell borttagning – {name}",
        "service": "Tjänst",
        "official": "Officiell sida",
        "privacy_policy": "Integritetspolicy",
        "before": "Innan du börjar",
        "identity": "Identifieringskrav",
        "steps": "Steg",
        "expect": "Vad du kan förvänta dig",
        "limitations": "Begränsningar",
        "response": (
            "Svarstid: normalt upp till en månad enligt GDPR Artikel 12.3 "
            "(kan förlängas med två månader)."
        ),
        "none": "Inga särskilda identifieringskrav angivna.",
        "default_step": "Öppna den officiella sidan och följ instruktionerna.",
        "cli_note": (
            "Detta verktyg kan inte slutföra BankID/MitID, CAPTCHA eller "
            "e-postbekräftelser åt dig."
        ),
        "not_guaranteed": "Borttagning är inte garanterad.",
        "finish": "När du har slutfört stegen på den officiella sidan, registrera det lokalt:",
    },
    "da": {
        "title": "Guide til manuel sletning – {name}",
        "service": "Tjeneste",
        "official": "Officiel side",
        "privacy_policy": "Privatlivspolitik",
        "before": "Før du begynder",
        "identity": "Identitetskrav",
        "steps": "Trin",
        "expect": "Det kan du forvente",
        "limitations": "Begrænsninger",
        "response": (
            "Svartid: normalt op til én måned i henhold til GDPR Artikel 12, "
            "stk. 3 (kan forlænges med to måneder)."
        ),
        "none": "Ingen særlige identitetskrav angivet.",
        "default_step": "Åbn den officielle side og følg instruktionerne.",
        "cli_note": (
            "Dette værktøj kan ikke gennemføre MitID/BankID, CAPTCHA eller "
            "e-mailbekræftelser for dig."
        ),
        "not_guaranteed": "Sletning er ikke garanteret.",
        "finish": "Når du har gennemført trinene på den officielle side, registrer det lokalt:",
    },
    "en": {
        "title": "Guided manual removal – {name}",
        "service": "Service",
        "official": "Official page",
        "privacy_policy": "Privacy policy",
        "before": "Before you start",
        "identity": "Identity requirements",
        "steps": "Steps",
        "expect": "What to expect",
        "limitations": "Limitations",
        "response": "Response window: usually up to one month; some services take longer.",
        "none": "No special identity requirements stated.",
        "default_step": "Open the official page and follow the instructions.",
        "cli_note": (
            "This CLI cannot complete BankID/MitID, CAPTCHA or email "
            "confirmation steps for you."
        ),
        "not_guaranteed": "Removal is not guaranteed.",
        "finish": (
            "When you have completed the official steps, record it locally:"
        ),
    },
}

_UNVERIFIED_WARNING = (
    "WARNING: This email address is unverified and must not be used for "
    "sending. This is a manual-only guide: do not send email to it. Use the "
    "official page instead."
)


def supported(pathway: Pathway) -> bool:
    """True when the pathway is handled as a guided manual workflow.

    Manual forms and self-service portals always qualify; email pathways only
    when unverified (unverified endpoints are never used for sending).
    """
    if pathway.type in MANUAL_PATHWAY_TYPES:
        return True
    return pathway.type == "email" and not pathway.verified


def render_guide(service: Service, pathway: Pathway, lang: str) -> str:
    """Render a printable step-by-step guide for one manual pathway."""
    labels = _LABELS.get(lang, _LABELS["en"])
    lines: list[str] = [labels["title"].format(name=service.display_name), ""]
    lines.append(f"{labels['service']}: {service.display_name} ({service.id})")
    lines.append(f"{labels['official']}: {pathway.endpoint}")
    lines.append(f"{labels['privacy_policy']}: {service.privacy_policy_url}")

    unverified_email = pathway.type == "email" and not pathway.verified
    if unverified_email:
        lines.extend(["", _UNVERIFIED_WARNING])

    lines.extend(["", f"{labels['before']}:"])
    lines.append(f"- {labels['identity']}:")
    if pathway.identity_required:
        for item in pathway.identity_required:
            lines.append(f"  - {item}")
    else:
        lines.append(f"  - {labels['none']}")

    strong_identity = [
        item
        for item in pathway.identity_required
        if "bankid" in item.lower() or "mitid" in item.lower()
    ]
    if strong_identity:
        lines.append(
            f"- This step requires {'/'.join(strong_identity)} — complete this "
            "yourself on the official site. Do not send ID documents by email."
        )

    lines.extend(["", f"{labels['steps']}:"])
    steps = pathway.steps or [labels["default_step"]]
    for idx, step in enumerate(steps, start=1):
        lines.append(f"{idx}. {step}")

    lines.extend(["", f"{labels['expect']}:"])
    lines.append(f"- {labels['response']}")
    if pathway.notes:
        lines.append(f"- {pathway.notes}")

    lines.extend(["", f"{labels['limitations']}:"])
    for limitation in service.limitations:
        lines.append(f"- {limitation}")
    lines.append(f"- {labels['cli_note']}")
    lines.append(f"- {labels['not_guaranteed']}")

    lines.extend(
        [
            "",
            labels["finish"],
            f"python privacy_reclaim.py --complete-manual {service.id}",
        ]
    )
    return "\n".join(lines) + "\n"
