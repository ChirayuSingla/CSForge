"""Explicit candidate → reviewed → published lifecycle, keyed by content hashes.

Review evidence records exactly which automatic checks ran. It never claims
human approval. Published lessons survive an unreviewed replacement candidate.
"""

import json
from datetime import datetime
from functools import lru_cache

from ...core.config import ROOT
from ...models.entities import LessonDraft, now
from ...schemas.learning import LessonContent

MANIFEST = ROOT / "backend/app/modules/learning/publication_manifest.json"
REVIEW_VERSION = "csforge-review-1"


@lru_cache(maxsize=1)
def manifest():
    if not MANIFEST.exists():
        return {"units": {}, "problems": {}}
    try:
        data = json.loads(MANIFEST.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {"units": {}, "problems": {}, "error": "Review manifest could not be read; no new revision is approved."}
    if not isinstance(data, dict):
        return {"units": {}, "problems": {}}
    return {
        kind: value if isinstance(value, dict) else {}
        for kind, value in [("units", data.get("units")), ("problems", data.get("problems"))]
    }


def valid_certificate(certificate, content_hash, kind="units"):
    if not isinstance(certificate, dict):
        return False
    checks = certificate.get("checks")
    minimum = 4 if kind == "units" else 2
    if not (
        certificate.get("content_hash") == content_hash
        and certificate.get("passed") is True
        and certificate.get("review_version") == REVIEW_VERSION
        and certificate.get("human_reviewed") is False
        and isinstance(checks, list)
        and len(checks) >= minimum
        and all(isinstance(check, str) and check.strip() for check in checks)
    ):
        return False
    try:
        return datetime.fromisoformat(certificate["reviewed_at"]).tzinfo is not None
    except (ValueError, KeyError, TypeError):
        return False


def stage(db, item, content_hash):
    identity = item["id"] + ":" + content_hash
    candidate = db.get(LessonDraft, identity)
    if not candidate:
        candidate = LessonDraft(
            id=identity,
            unit_id=item["id"],
            topic_id=item["topic_id"],
            title=item["title"],
            tier=item["tier"],
            content_hash=content_hash,
            content=LessonContent.model_validate(item["content"]).model_dump(),
            state="generated",
            review={},
        )
        db.add(candidate)
    certificate = manifest().get("units", {}).get(item["id"])
    approved = valid_certificate(certificate, content_hash)
    if approved:
        if candidate.state != "published":
            candidate.state = "reviewed"
        candidate.review = certificate
    return candidate, certificate if approved else None


def publication_data(certificate):
    return {
        "content_hash": certificate["content_hash"],
        "review_version": REVIEW_VERSION,
        "reviewed_at": certificate["reviewed_at"],
        "reviewer": "Automated structure, linkage and isolated execution checks",
        "human_reviewed": False,
        "checks": certificate["checks"],
    }


def publish_metadata(row, certificate):
    row.publication_state = "published"
    row.publication = publication_data(certificate)
    row.published_at = row.published_at or now()


def published(unit):
    return unit.publication_state == "published"
