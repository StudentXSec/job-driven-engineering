
"""Generate and verify structured monitoring evidence."""

import hashlib
import hmac
import json
import os
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

from src.config import Config
from src.engine import summarize_results
from src.models import ControlResult


def utc_now() -> str:
    """Return the current UTC timestamp."""

    return datetime.now(timezone.utc).isoformat()


def generate_run_id() -> str:
    """Generate a unique timestamped execution identifier."""

    timestamp = datetime.now(timezone.utc).strftime(
        "%Y%m%dT%H%M%SZ"
    )

    return f"{timestamp}-{uuid4().hex}"


def build_evidence(
    config: Config,
    results: list[ControlResult],
    run_id: str,
    started_at: str,
) -> dict:
    """Build a structured monitoring evidence document."""

    return {
        "schema_version": config.schema_version,
        "run_id": run_id,
        "project": config.project_name,
        "environment": config.environment,
        "started_at": started_at,
        "completed_at": utc_now(),
        "scope": {
            "account_id": config.account_id,
            "region": config.aws_region,
            "monitored_buckets": list(
                config.monitored_buckets
            ),
            "cloudtrail_name": config.cloudtrail_name,
        },
        "summary": summarize_results(results),
        "results": [
            result.to_dict()
            for result in results
        ],
    }


def serialize_evidence(document: dict) -> bytes:
    """Serialize evidence deterministically."""

    return (
        json.dumps(
            document,
            indent=2,
            sort_keys=True,
            ensure_ascii=False,
            allow_nan=False,
        ) + "\n"
    ).encode("utf-8")


def _write_secure_file(
    path: Path,
    content: bytes,
) -> None:
    """Create a private file without overwriting existing data."""

    descriptor = os.open(
        path,
        os.O_WRONLY | os.O_CREAT | os.O_EXCL,
        0o600,
    )

    with os.fdopen(descriptor, "wb") as file:
        file.write(content)


def write_local_evidence(
    document: dict,
    output_dir: Path = Path("evidence/raw"),
) -> Path:
    """Persist evidence using restrictive permissions."""

    run_id = document["run_id"]

    if (
        not isinstance(run_id, str)
        or not run_id
        or not all(
            character.isascii()
            and (
                character.isalnum()
                or character in "-_"
            )
            for character in run_id
        )
    ):
        raise ValueError("Invalid evidence run ID.")

    content = serialize_evidence(document)

    output_dir.mkdir(
        mode=0o700,
        parents=True,
        exist_ok=True,
    )

    file_path = output_dir / f"{run_id}.json"

    _write_secure_file(file_path, content)

    return file_path


def calculate_sha256(content: bytes) -> str:
    """Calculate the SHA-256 digest of evidence bytes."""

    return hashlib.sha256(content).hexdigest()


def write_checksum(evidence_path: Path) -> Path:
    """Create a private detached SHA-256 checksum."""

    digest = calculate_sha256(
        evidence_path.read_bytes()
    )

    checksum_path = evidence_path.with_suffix(
        ".json.sha256"
    )

    content = (
        f"{digest}  {evidence_path.name}\n"
    ).encode("utf-8")

    _write_secure_file(checksum_path, content)

    return checksum_path


def verify_evidence(evidence_path: Path) -> bool:
    """Verify evidence against its detached checksum."""

    checksum_path = evidence_path.with_suffix(
        ".json.sha256"
    )

    try:
        stored = checksum_path.read_text(
            encoding="utf-8"
        ).strip()

        expected_digest, filename = stored.split(
            maxsplit=1
        )

        if filename != evidence_path.name:
            return False

        if len(expected_digest) != 64:
            return False

        if any(
            character not in "0123456789abcdef"
            for character in expected_digest
        ):
            return False

        actual_digest = calculate_sha256(
            evidence_path.read_bytes()
        )

        return hmac.compare_digest(
            expected_digest,
            actual_digest,
        )

    except (OSError, ValueError):
        return False
