"""Jurisdiction-aware request templates (sv / da / en), plain text UTF-8."""

from __future__ import annotations

from .mailutil import sanitize_header
from .profile import Profile
from .registry import Pathway, Service

SUPPORTED_TEMPLATE_LANGUAGES = ("sv", "da", "en")

SUBJECT_TEMPLATES = {
    "sv": "Begäran om borttagning av personuppgifter – {name}",
    "da": "Anmodning om sletning af personoplysninger – {name}",
    "en": "Request for removal of personal information – {name}",
}

_RIGHT_LABELS = {
    "sv": {
        "gdpr-art-17": "radering av mina personuppgifter",
        "gdpr-art-21": "invändning mot behandling av mina personuppgifter",
        "marketing": "invändning mot direktmarknadsföring",
        "ccpa-deletion": "borttagning av mina personuppgifter",
    },
    "da": {
        "gdpr-art-17": "sletning af mine personoplysninger",
        "gdpr-art-21": "indsigelse mod behandling af mine personoplysninger",
        "marketing": "indsigelse mod direkte markedsføring",
        "ccpa-deletion": "sletning af mine personoplysninger",
    },
    "en": {
        "gdpr-art-17": "removal of my personal information",
        "gdpr-art-21": "objection to processing of my personal information",
        "marketing": "objection to direct marketing",
        "ccpa-deletion": "deletion of my personal information",
    },
}


class TemplateError(ValueError):
    """Raised when a language or template input is not supported."""


def choose_language(service: Service, override: str) -> str:
    """Resolve the template language: explicit sv/da/en or auto -> default."""
    if override == "auto":
        lang = service.default_language
    elif override in SUPPORTED_TEMPLATE_LANGUAGES:
        lang = override
    else:
        raise TemplateError(
            f"unsupported language '{override}' "
            f"(expected one of sv, da, en, auto)"
        )
    if lang not in SUPPORTED_TEMPLATE_LANGUAGES:
        raise TemplateError(f"unsupported template language '{lang}'")
    return lang


def _optional_lines(p: Profile, lang: str) -> list[str]:
    labels = {
        "sv": ("Ort", "Postnummer", "Födelseår"),
        "da": ("By", "Postnummer", "Fødselsår"),
        "en": ("City", "Postal code", "Birth year"),
    }[lang]
    lines: list[str] = []
    for label, value in (
        (labels[0], p.city),
        (labels[1], p.postal_code),
        (labels[2], p.birth_year),
    ):
        if value is not None and str(value).strip():
            safe_value = sanitize_header(str(value).strip())
            lines.append(f"{label}: {safe_value}")
    return lines


def _rights_phrase(service: Service, lang: str) -> str:
    labels = _RIGHT_LABELS[lang]
    parts: list[str] = []
    for right in service.rights:
        label = labels.get(right)
        if label and label not in parts:
            parts.append(label)
    if not parts:
        parts.append(labels["gdpr-art-17"] if lang != "en" else labels["ccpa-deletion"])
    return ", ".join(parts)


def _render_sv(service: Service, p: Profile, name: str, lang: str) -> str:
    lines = [
        "Hej,",
        "",
        "Jag kontaktar er med en vänlig och frivillig begäran om att ta bort "
        "eller blockera uppgifterna om mig i er tjänst.",
        "",
        f"Jag heter {name} och nås på {p.email}.",
    ]
    optional = _optional_lines(p, lang)
    if optional:
        lines.extend(optional)
    lines.extend(
        [
            "",
            f"Uppgifterna gäller tjänsten {service.display_name} "
            f"({service.company_name}).",
            f"Begäran: {_rights_phrase(service, lang)}.",
            "",
            "Jag ber er pröva min begäran enligt gällande regler; i den mån GDPR "
            "är tillämplig på er behandling åberopar jag rätten till radering "
            "enligt Artikel 17 i GDPR och ber er svara inom en månad enligt "
            "Artikel 12.3.",
        ]
    )
    if "gdpr_art17_imy_2026" in service.rights:
        lines.extend(
            [
                "",
                "Jag har tagit del av att IMY den 3 november 2026 fattade beslut "
                "i ärenden som bland annat rör MrKoll. Jag nämner detta som "
                "information om rättsläget och ber er pröva min begäran utifrån "
                "de regler som gäller för er behandling.",
            ]
        )
    lines.extend(
        [
            "",
            "Med vänliga hälsningar,",
            name,
            p.email,
        ]
    )
    return "\n".join(lines)


def _render_da(service: Service, p: Profile, name: str, lang: str) -> str:
    lines = [
        "Hej,",
        "",
        "Jeg henvender mig for at anmode om sletning af mine personoplysninger "
        f"i jeres tjeneste {service.display_name} ({service.company_name}).",
        "",
        f"Jeg hedder {name} og kan kontaktes på {p.email}.",
    ]
    optional = _optional_lines(p, lang)
    if optional:
        lines.extend(optional)
    lines.extend(
        [
            "",
            "Jeg anmoder om sletning af mine personoplysninger i henhold til "
            "Artikel 17 i GDPR.",
        ]
    )
    if "marketing" in service.rights or "gdpr-art-21" in service.rights:
        lines.append(
            "Hvis I behandler mine oplysninger til direkte markedsføring, "
            "gør jeg samtidig indsigelse i henhold til Artikel 21, stk. 2 i GDPR."
        )
    lines.extend(
        [
            "Jeg beder om svar inden for én måned i henhold til Artikel 12, "
            "stk. 3 i GDPR.",
            "",
            "Hvis I kræver yderligere identitetsverifikation, er jeg villig til "
            "at bruge den officielle sikre verifikationsprocedure (f.eks. "
            "MitID) på jeres officielle side. Jeg sender ikke ID-dokumenter "
            "pr. e-mail.",
            "",
            "Med venlig hilsen,",
            name,
            p.email,
        ]
    )
    return "\n".join(lines)


def _render_en(service: Service, p: Profile, name: str, lang: str) -> str:
    lines = [
        "Hello,",
        "",
        f"I am writing to request the opt-out and removal of my personal "
        f"information from {service.display_name} ({service.company_name}).",
        "",
        f"My name is {name} and my email address is {p.email}.",
    ]
    optional = _optional_lines(p, lang)
    if optional:
        lines.extend(optional)
    lines.extend(
        [
            "",
            "Please remove or suppress my listing and personal information "
            "from your service and any related public-facing listings.",
            "",
            "If your company is a CCPA business, please treat this as a "
            "deletion request under the California Consumer Privacy Act, "
            "Cal. Civ. Code § 1798.105.",
            "",
            "You can reply to me at the email address above.",
            "",
            "Thank you,",
            name,
            p.email,
        ]
    )
    return "\n".join(lines)


_RENDERERS = {
    "sv": _render_sv,
    "da": _render_da,
    "en": _render_en,
}


def render_request(
    service: Service, pathway: Pathway, p: Profile, lang: str
) -> tuple[str, str]:
    """Render (subject, body) for one service/pathway/profile in ``lang``."""
    if lang not in SUPPORTED_TEMPLATE_LANGUAGES:
        raise TemplateError(
            f"unsupported language '{lang}' "
            f"(expected one of {', '.join(SUPPORTED_TEMPLATE_LANGUAGES)})"
        )
    # Sanitize the name before it goes into any header (or body) line.
    name = sanitize_header(p.name)
    subject = SUBJECT_TEMPLATES[lang].format(name=name)
    body = _RENDERERS[lang](service, p, name, lang)
    return subject, body
