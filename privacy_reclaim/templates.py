"""Jurisdiction-aware request templates (sv / da / en), plain text UTF-8.

The legal content variant is derived ONLY from ``service.country`` (SE, DK,
US). The language selects only the translation of that variant.
"""

from __future__ import annotations

from .mailutil import sanitize_header
from .profile import Profile
from .registry import Pathway, Service

SUPPORTED_TEMPLATE_LANGUAGES = ("sv", "da", "en")
SUPPORTED_VARIANTS = ("SE", "DK", "US")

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

_OPTIONAL_LABELS = {
    "sv": ("Ort", "Postnummer", "Födelseår"),
    "da": ("By", "Postnummer", "Fødselsår"),
    "en": ("City", "Postal code", "Birth year"),
}

_SE_TEXT = {
    "sv": {
        "greeting": "Hej,",
        "intro": (
            "Jag kontaktar er med en vänlig och frivillig begäran om att ta "
            "bort eller blockera uppgifterna om mig i er tjänst."
        ),
        "about": "Uppgifterna gäller tjänsten {display_name} ({company_name}).",
        "request": "Begäran: {rights}.",
        "conditional": (
            "Jag ber er pröva min begäran enligt gällande regler; i den mån "
            "GDPR är tillämplig på er behandling åberopar jag rätten till "
            "radering enligt Artikel 17 i GDPR och ber er svara inom en månad "
            "enligt Artikel 12.3."
        ),
        "imy": (
            "Jag har tagit del av att IMY den 3 november 2026 fattade beslut i "
            "ärenden som bland annat rör MrKoll. Jag nämner detta som "
            "information om rättsläget och ber er pröva min begäran utifrån de "
            "regler som gäller för er behandling."
        ),
        "closing": "Med vänliga hälsningar,",
    },
    "da": {
        "greeting": "Hej,",
        "intro": (
            "Jeg kontakter jer med en venlig og frivillig anmodning om at "
            "fjerne eller blokere oplysningerne om mig i jeres tjeneste."
        ),
        "about": "Oplysningerne gælder tjenesten {display_name} ({company_name}).",
        "request": "Anmodning: {rights}.",
        "conditional": (
            "Jeg beder jer vurdere min anmodning efter de gældende regler; i "
            "det omfang GDPR er anvendelig på jeres behandling påberåber jeg "
            "mig retten til sletning i henhold til Artikel 17 i GDPR og beder "
            "om svar inden for én måned i henhold til Artikel 12.3."
        ),
        "imy": (
            "Jeg har bemærket, at IMY den 3. november 2026 traf afgørelse i "
            "sager, der blandt andet vedrører MrKoll. Jeg nævner dette som "
            "information om retstilstanden og beder jer vurdere min anmodning "
            "ud fra de regler, der gælder for jeres behandling."
        ),
        "closing": "Med venlig hilsen,",
    },
    "en": {
        "greeting": "Hello,",
        "intro": (
            "I am contacting you with a polite, voluntary request to remove or "
            "block the information about me in your service."
        ),
        "about": "The information concerns the service {display_name} ({company_name}).",
        "request": "Request: {rights}.",
        "conditional": (
            "I ask you to assess my request under the applicable rules; to "
            "the extent that the GDPR applies to your processing, I invoke "
            "the right to erasure under Article 17 of the GDPR and ask for a "
            "response within one month under Article 12.3."
        ),
        "imy": (
            "I am aware that IMY issued decisions on 3 November 2026 in cases "
            "concerning, among others, MrKoll. I mention this as factual "
            "information about the legal situation and ask you to assess my "
            "request under the rules applicable to your processing."
        ),
        "closing": "Kind regards,",
    },
}

_DK_TEXT = {
    "sv": {
        "greeting": "Hej,",
        "intro": (
            "Jag kontaktar er för att begära radering av mina personuppgifter "
            "i tjänsten {display_name} ({company_name})."
        ),
        "request": "Jag begär radering av mina personuppgifter enligt Artikel 17 i GDPR.",
        "objection": (
            "Om ni behandlar mina uppgifter för direktmarknadsföring invänder "
            "jag samtidigt enligt Artikel 21.2 i GDPR."
        ),
        "deadline": "Jag ber om svar inom en månad enligt Artikel 12.3 i GDPR.",
        "verify": (
            "Om ni kräver ytterligare identitetsverifiering är jag beredd att "
            "använda den officiella säkra verifieringsproceduren (t.ex. "
            "MitID) på er officiella sida. Jag skickar inte ID-dokument via "
            "e-post."
        ),
        "closing": "Med vänliga hälsningar,",
    },
    "da": {
        "greeting": "Hej,",
        "intro": (
            "Jeg henvender mig for at anmode om sletning af mine "
            "personoplysninger i jeres tjeneste {display_name} ({company_name})."
        ),
        "request": (
            "Jeg anmoder om sletning af mine personoplysninger i henhold til "
            "Artikel 17 i GDPR."
        ),
        "objection": (
            "Hvis I behandler mine oplysninger til direkte markedsføring, gør "
            "jeg samtidig indsigelse i henhold til Artikel 21, stk. 2 i GDPR."
        ),
        "deadline": (
            "Jeg beder om svar inden for én måned i henhold til Artikel 12, "
            "stk. 3 i GDPR."
        ),
        "verify": (
            "Hvis I kræver yderligere identitetsverifikation, er jeg villig "
            "til at bruge den officielle sikre verifikationsprocedure (f.eks. "
            "MitID) på jeres officielle side. Jeg sender ikke ID-dokumenter "
            "pr. e-mail."
        ),
        "closing": "Med venlig hilsen,",
    },
    "en": {
        "greeting": "Hello,",
        "intro": (
            "I am writing to request the deletion of my personal information "
            "from {display_name} ({company_name})."
        ),
        "request": (
            "I request deletion of my personal information under Article 17 "
            "of the GDPR."
        ),
        "objection": (
            "If you process my information for direct marketing, I also "
            "object under Article 21(2) of the GDPR."
        ),
        "deadline": (
            "I ask for a response within one month under Article 12.3 of the "
            "GDPR."
        ),
        "verify": (
            "If you require further identity verification, I am willing to "
            "use the official secure verification procedure (e.g. MitID) on "
            "your official site. I do not send ID documents by email."
        ),
        "closing": "Kind regards,",
    },
}

_US_TEXT = {
    "sv": {
        "greeting": "Hej,",
        "intro": (
            "Jag skriver för att begära att mina personuppgifter tas bort "
            "eller döljs från {display_name} ({company_name})."
        ),
        "request": (
            "Vänligen ta bort eller dölj min uppgift och mina personuppgifter "
            "från er tjänst och relaterade offentliga listningar."
        ),
        "ccpa": (
            "Om ert företag är ett CCPA-företag ber jag er behandla detta som "
            "en begäran om radering enligt California Consumer Privacy Act, "
            "Cal. Civ. Code § 1798.105."
        ),
        "reply": "Ni kan svara mig på e-postadressen ovan.",
        "closing": "Tack,",
    },
    "da": {
        "greeting": "Hej,",
        "intro": (
            "Jeg skriver for at anmode om, at mine personoplysninger fjernes "
            "eller skjules fra {display_name} ({company_name})."
        ),
        "request": (
            "Fjern venligst min oplysning og mine personoplysninger fra jeres "
            "tjeneste og relaterede offentlige visninger."
        ),
        "ccpa": (
            "Hvis jeres virksomhed er en CCPA-virksomhed, beder jeg jer "
            "behandle dette som en anmodning om sletning i henhold til "
            "California Consumer Privacy Act, Cal. Civ. Code § 1798.105."
        ),
        "reply": "I kan svare mig på e-mailadressen ovenfor.",
        "closing": "Tak,",
    },
    "en": {
        "greeting": "Hello,",
        "intro": (
            "I am writing to request the opt-out and removal of my personal "
            "information from {display_name} ({company_name})."
        ),
        "request": (
            "Please remove or suppress my listing and personal information "
            "from your service and any related public-facing listings."
        ),
        "ccpa": (
            "If your company is a CCPA business, please treat this as a "
            "deletion request under the California Consumer Privacy Act, "
            "Cal. Civ. Code § 1798.105."
        ),
        "reply": "You can reply to me at the email address above.",
        "closing": "Thank you,",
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
    labels = _OPTIONAL_LABELS[lang]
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
        parts.append(labels["gdpr-art-17"])
    return ", ".join(parts)


def _render_se(service: Service, p: Profile, name: str, lang: str) -> str:
    text = _SE_TEXT[lang]
    lines = [text["greeting"], "", text["intro"], ""]
    lines.append(_identify_line(lang, name, p.email))
    optional = _optional_lines(p, lang)
    if optional:
        lines.extend(optional)
    lines.extend(
        [
            "",
            text["about"].format(
                display_name=service.display_name,
                company_name=service.company_name,
            ),
            text["request"].format(rights=_rights_phrase(service, lang)),
            "",
            text["conditional"],
        ]
    )
    if "gdpr_art17_imy_2026" in service.rights:
        lines.extend(["", text["imy"]])
    lines.extend(["", text["closing"], name, p.email])
    return "\n".join(lines)


def _render_dk(service: Service, p: Profile, name: str, lang: str) -> str:
    text = _DK_TEXT[lang]
    lines = [
        text["greeting"],
        "",
        text["intro"].format(
            display_name=service.display_name,
            company_name=service.company_name,
        ),
        "",
        _identify_line(lang, name, p.email),
    ]
    optional = _optional_lines(p, lang)
    if optional:
        lines.extend(optional)
    lines.extend(["", text["request"]])
    if "marketing" in service.rights or "gdpr-art-21" in service.rights:
        lines.append(text["objection"])
    lines.extend(
        [
            text["deadline"],
            "",
            text["verify"],
            "",
            text["closing"],
            name,
            p.email,
        ]
    )
    return "\n".join(lines)


def _render_us(service: Service, p: Profile, name: str, lang: str) -> str:
    text = _US_TEXT[lang]
    lines = [
        text["greeting"],
        "",
        text["intro"].format(
            display_name=service.display_name,
            company_name=service.company_name,
        ),
        "",
        _identify_line(lang, name, p.email),
    ]
    optional = _optional_lines(p, lang)
    if optional:
        lines.extend(optional)
    lines.extend(
        [
            "",
            text["request"],
            "",
            text["ccpa"],
            "",
            text["reply"],
            "",
            text["closing"],
            name,
            p.email,
        ]
    )
    return "\n".join(lines)


def _identify_line(lang: str, name: str, email: str) -> str:
    if lang == "sv":
        return f"Jag heter {name} och nås på {email}."
    if lang == "da":
        return f"Jeg hedder {name} og kan kontaktes på {email}."
    return f"My name is {name} and my email address is {email}."


_RENDERERS = {
    "SE": _render_se,
    "DK": _render_dk,
    "US": _render_us,
}


def render_request(
    service: Service, pathway: Pathway, p: Profile, lang: str
) -> tuple[str, str]:
    """Render (subject, body) for one service/pathway/profile in ``lang``.

    Legal content variant comes from ``service.country``; ``lang`` only selects
    the translation.
    """
    if lang not in SUPPORTED_TEMPLATE_LANGUAGES:
        raise TemplateError(
            f"unsupported language '{lang}' "
            f"(expected one of {', '.join(SUPPORTED_TEMPLATE_LANGUAGES)})"
        )
    country = (service.country or service.jurisdiction or "").upper()
    if country not in SUPPORTED_VARIANTS:
        raise TemplateError(
            f"unsupported jurisdiction '{country}' "
            f"(expected one of {', '.join(SUPPORTED_VARIANTS)})"
        )
    # Sanitize the name before it goes into any header (or body) line.
    name = sanitize_header(p.name)
    subject = SUBJECT_TEMPLATES[lang].format(name=name)
    body = _RENDERERS[country](service, p, name, lang)
    return subject, body
