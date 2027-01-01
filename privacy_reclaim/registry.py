"""Registry model, loading and validation for verified removal pathways."""

from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path
from typing import Any

SUPPORTED_COUNTRIES = ("SE", "DK", "US", "EU")
LANGUAGES = ("sv", "da", "en", "auto")

PATHWAY_TYPES = ("email", "manual_form", "self_service")
SERVICE_STATUSES = ("active", "inactive")

_ID_RE = re.compile(r"^[a-z]{2}-[a-z0-9-]+$")
_ADDR_SPEC_RE = re.compile(
    r"^[A-Za-z0-9.!#$%&'*+/=?^_`{|}~-]+@"
    r"[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?"
    r"(?:\.[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?)+$"
)

SERVICE_FIELDS = (
    "id",
    "canonical_id",
    "display_name",
    "country",
    "website",
    "privacy_policy_url",
    "company_name",
    "company_group",
    "aliases",
    "pathways",
    "rights",
    "jurisdiction",
    "default_language",
    "limitations",
    "sources",
    "last_verified",
    "status",
)

PATHWAY_FIELDS = (
    "id",
    "type",
    "endpoint",
    "verified",
    "identity_required",
    "steps",
    "notes",
    "source_url",
    "verified_date",
)

TOP_LEVEL_FILE_FIELDS = ("country", "services")


class RegistryError(ValueError):
    """Raised when a registry file is missing, malformed or fails validation."""


@dataclass
class Pathway:
    id: str
    type: str
    endpoint: str
    verified: bool
    identity_required: list[str] = field(default_factory=list)
    steps: list[str] = field(default_factory=list)
    notes: str = ""
    source_url: str = ""
    verified_date: str = ""


@dataclass
class Service:
    id: str
    canonical_id: str
    display_name: str
    country: str
    website: str
    privacy_policy_url: str
    company_name: str
    company_group: str
    aliases: list[str]
    pathways: list[Pathway]
    rights: list[str]
    jurisdiction: str
    default_language: str
    limitations: list[str]
    sources: list[dict]
    last_verified: str
    status: str


def dedup_key(pathway: Pathway) -> str:
    """Normalized endpoint key used for duplicate-request prevention."""
    return pathway.endpoint.strip().lower()


def _is_iso_date(value: Any) -> bool:
    if not isinstance(value, str):
        return False
    try:
        parsed = date.fromisoformat(value)
    except ValueError:
        return False
    return parsed.isoformat() == value


def _is_https_url(value: Any) -> bool:
    if not isinstance(value, str):
        return False
    return value.startswith("https://") and len(value) > len("https://") and " " not in value


def _is_str_list(value: Any) -> bool:
    return isinstance(value, list) and all(isinstance(item, str) for item in value)


def _validate_pathway(data: Any, label: str) -> list[str]:
    errors: list[str] = []
    if not isinstance(data, dict):
        return [f"{label}: pathway must be an object"]

    for key in PATHWAY_FIELDS:
        if key not in data:
            errors.append(f"{label}: missing required field '{key}'")

    for key in data:
        if key not in PATHWAY_FIELDS:
            errors.append(f"{label}: unknown field '{key}'")

    if "id" in data and (not isinstance(data["id"], str) or not data["id"].strip()):
        errors.append(f"{label}: 'id' must be a non-empty string")

    pathway_type = data.get("type")
    if "type" in data and pathway_type not in PATHWAY_TYPES:
        errors.append(
            f"{label}: 'type' must be one of {', '.join(PATHWAY_TYPES)}"
        )

    if "verified" in data and not isinstance(data["verified"], bool):
        errors.append(f"{label}: 'verified' must be a boolean")

    if "endpoint" in data:
        endpoint = data["endpoint"]
        if not isinstance(endpoint, str):
            errors.append(f"{label}: 'endpoint' must be a string")
        elif pathway_type == "email":
            if not _ADDR_SPEC_RE.match(endpoint):
                errors.append(f"{label}: invalid email 'endpoint'")
        elif pathway_type in ("manual_form", "self_service"):
            if not _is_https_url(endpoint):
                errors.append(f"{label}: 'endpoint' must be an https URL")
        elif not endpoint.strip():
            errors.append(f"{label}: 'endpoint' must be a non-empty string")

    for list_field in ("identity_required", "steps"):
        if list_field in data and not _is_str_list(data[list_field]):
            errors.append(f"{label}: '{list_field}' must be a list of strings")

    if "notes" in data and not isinstance(data["notes"], str):
        errors.append(f"{label}: 'notes' must be a string")

    if "source_url" in data and not _is_https_url(data["source_url"]):
        errors.append(f"{label}: 'source_url' must be an https URL")

    if "verified_date" in data and not _is_iso_date(data["verified_date"]):
        errors.append(f"{label}: 'verified_date' must be an ISO date (YYYY-MM-DD)")

    return errors


def validate_service(data: dict) -> list[str]:
    """Validate one service object. Returns a list of error strings (empty = valid)."""
    errors: list[str] = []
    if not isinstance(data, dict):
        return ["service must be an object"]

    service_id = data.get("id", "<no id>")
    label = f"service {service_id}"

    for key in SERVICE_FIELDS:
        if key not in data:
            errors.append(f"{label}: missing required field '{key}'")

    for key in data:
        if key not in SERVICE_FIELDS:
            errors.append(f"{label}: unknown field '{key}'")

    if "id" in data:
        if not isinstance(data["id"], str) or not _ID_RE.match(data["id"]):
            errors.append(
                f"{label}: 'id' must match ^[a-z]{{2}}-[a-z0-9-]+$"
            )

    for str_field in (
        "canonical_id",
        "display_name",
        "company_name",
        "company_group",
        "jurisdiction",
    ):
        if str_field in data and (
            not isinstance(data[str_field], str) or not data[str_field].strip()
        ):
            errors.append(f"{label}: '{str_field}' must be a non-empty string")

    if "country" in data and data["country"] not in SUPPORTED_COUNTRIES:
        errors.append(
            f"{label}: 'country' must be one of {', '.join(SUPPORTED_COUNTRIES)}"
        )

    for url_field in ("website", "privacy_policy_url"):
        if url_field in data and not _is_https_url(data[url_field]):
            errors.append(f"{label}: '{url_field}' must be an https URL")

    if "default_language" in data and data["default_language"] not in ("sv", "da", "en"):
        errors.append(f"{label}: 'default_language' must be one of sv, da, en")

    if "status" in data and data["status"] not in SERVICE_STATUSES:
        errors.append(
            f"{label}: 'status' must be one of {', '.join(SERVICE_STATUSES)}"
        )

    if "last_verified" in data and not _is_iso_date(data["last_verified"]):
        errors.append(f"{label}: 'last_verified' must be an ISO date (YYYY-MM-DD)")

    for list_field in ("aliases", "rights", "limitations"):
        if list_field in data and not _is_str_list(data[list_field]):
            errors.append(f"{label}: '{list_field}' must be a list of strings")

    if "sources" in data:
        sources = data["sources"]
        if not isinstance(sources, list):
            errors.append(f"{label}: 'sources' must be a list")
        else:
            for idx, source in enumerate(sources):
                if not isinstance(source, dict):
                    errors.append(f"{label}: sources[{idx}] must be an object")
                    continue
                for key in source:
                    if key not in ("url", "date"):
                        errors.append(
                            f"{label}: sources[{idx}] has unknown field '{key}'"
                        )
                if "url" not in source or not _is_https_url(source.get("url")):
                    errors.append(f"{label}: sources[{idx}].url must be an https URL")
                if "date" not in source or not _is_iso_date(source.get("date")):
                    errors.append(
                        f"{label}: sources[{idx}].date must be an ISO date (YYYY-MM-DD)"
                    )

    if "pathways" in data:
        pathways = data["pathways"]
        if not isinstance(pathways, list):
            errors.append(f"{label}: 'pathways' must be a list")
        else:
            seen_pathway_ids: set[str] = set()
            for idx, pathway in enumerate(pathways):
                pathway_label = f"{label} pathway[{idx}]"
                pathway_errors = _validate_pathway(pathway, pathway_label)
                errors.extend(pathway_errors)
                if isinstance(pathway, dict) and isinstance(pathway.get("id"), str):
                    pid = pathway["id"]
                    if pid in seen_pathway_ids:
                        errors.append(f"{label}: duplicate pathway id '{pid}'")
                    seen_pathway_ids.add(pid)

    return errors


def _build_service(data: dict) -> Service:
    pathways = [
        Pathway(
            id=p["id"],
            type=p["type"],
            endpoint=p["endpoint"],
            verified=p["verified"],
            identity_required=list(p["identity_required"]),
            steps=list(p["steps"]),
            notes=p["notes"],
            source_url=p["source_url"],
            verified_date=p["verified_date"],
        )
        for p in data["pathways"]
    ]
    return Service(
        id=data["id"],
        canonical_id=data["canonical_id"],
        display_name=data["display_name"],
        country=data["country"],
        website=data["website"],
        privacy_policy_url=data["privacy_policy_url"],
        company_name=data["company_name"],
        company_group=data["company_group"],
        aliases=list(data["aliases"]),
        pathways=pathways,
        rights=list(data["rights"]),
        jurisdiction=data["jurisdiction"],
        default_language=data["default_language"],
        limitations=list(data["limitations"]),
        sources=[dict(s) for s in data["sources"]],
        last_verified=data["last_verified"],
        status=data["status"],
    )


def load_registry(country: str, directory: Path) -> list[Service]:
    """Load and validate the registry file for ``country`` from ``directory``.

    Two filename conventions are supported: ``<cc>.json`` (real registries in
    ``registries/``) and ``registry_<cc>.json`` (test fixtures). Precedence is
    deterministic: ``<cc>.json`` wins when both files exist in the same
    directory.
    """
    if country not in SUPPORTED_COUNTRIES:
        raise RegistryError(
            f"unsupported country code '{country}' "
            f"(expected one of {', '.join(SUPPORTED_COUNTRIES)})"
        )

    # Real registries live in registries/<cc>.json; test fixtures use
    # tests/fixtures/registry_<cc>.json, so accept both names.
    # Deterministic precedence: <cc>.json wins if both exist.
    directory_path = Path(directory)
    candidates = [
        directory_path / f"{country.lower()}.json",
        directory_path / f"registry_{country.lower()}.json",
    ]
    path = next((c for c in candidates if c.exists()), candidates[0])
    try:
        raw_text = path.read_text(encoding="utf-8")
    except OSError as exc:
        raise RegistryError(f"cannot read registry file {path}: {exc}") from exc
    try:
        data = json.loads(raw_text)
    except json.JSONDecodeError as exc:
        raise RegistryError(f"invalid JSON in {path}: {exc}") from exc

    if not isinstance(data, dict):
        raise RegistryError(f"{path}: top level must be an object")

    errors: list[str] = []
    for key in TOP_LEVEL_FILE_FIELDS:
        if key not in data:
            errors.append(f"file: missing required field '{key}'")
    for key in data:
        if key not in TOP_LEVEL_FILE_FIELDS:
            errors.append(f"file: unknown field '{key}'")

    if data.get("country") != country:
        errors.append(
            f"file: 'country' must be '{country}' (got {data.get('country')!r})"
        )

    services_raw = data.get("services")
    if not isinstance(services_raw, list):
        errors.append("file: 'services' must be a list")
        services_raw = []

    seen_ids: set[str] = set()
    for idx, svc in enumerate(services_raw):
        svc_errors = validate_service(svc)
        errors.extend(svc_errors)
        if isinstance(svc, dict):
            svc_id = svc.get("id")
            if isinstance(svc_id, str):
                if svc_id in seen_ids:
                    errors.append(f"file: duplicate service id '{svc_id}'")
                seen_ids.add(svc_id)
            if svc.get("country") != country:
                errors.append(
                    f"service {svc_id}: 'country' must match file country '{country}'"
                )

    if errors:
        raise RegistryError(f"{path}: " + "; ".join(errors))

    return [_build_service(svc) for svc in services_raw]


def resolve_services(countries: list[str], directory: Path) -> list[Service]:
    """Load services for several countries, de-duplicated by id, order preserved."""
    resolved: list[Service] = []
    seen_ids: set[str] = set()
    for country in countries:
        for service in load_registry(country, directory):
            if service.id not in seen_ids:
                seen_ids.add(service.id)
                resolved.append(service)
    return resolved
