
"""Persist verified monitoring evidence in Amazon S3."""

import base64
import hashlib
import hmac
from pathlib import Path

from src.aws_client import AWSClients
from src.config import Config
from src.evidence import calculate_sha256


def upload_evidence(
    aws: AWSClients,
    config: Config,
    evidence_path: Path,
) -> dict:
    """Upload verified evidence without replacing an existing object."""

    content = evidence_path.read_bytes()

    checksum_path = evidence_path.with_suffix(
        ".json.sha256"
    )

    stored_checksum = checksum_path.read_text(
        encoding="utf-8"
    ).strip()

    digest = calculate_sha256(content)

    expected_checksum = (
        f"{digest}  {evidence_path.name}"
    )

    if not hmac.compare_digest(
        stored_checksum,
        expected_checksum,
    ):
        raise ValueError(
            "Evidence integrity verification failed."
        )

    checksum_base64 = base64.b64encode(
        hashlib.sha256(content).digest()
    ).decode("ascii")

    object_key = f"runs/{evidence_path.name}"

    s3 = aws.get("s3")

    response = s3.put_object(
        Bucket=config.evidence_bucket,
        Key=object_key,
        Body=content,
        ContentType="application/json",
        ServerSideEncryption="AES256",
        ChecksumAlgorithm="SHA256",
        ChecksumSHA256=checksum_base64,
        IfNoneMatch="*",
        ExpectedBucketOwner=config.account_id,
        Metadata={
            "sha256": digest,
        },
    )

    returned_checksum = response.get(
        "ChecksumSHA256"
    )

    if returned_checksum != checksum_base64:
        raise RuntimeError(
            "S3 checksum confirmation failed."
        )

    return {
        "bucket": config.evidence_bucket,
        "key": object_key,
        "sha256": digest,
        "version_id": response.get("VersionId"),
        "checksum_verified": True,
    }
