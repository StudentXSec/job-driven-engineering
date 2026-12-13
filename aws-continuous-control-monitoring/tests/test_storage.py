
"""Unit tests for secure S3 evidence storage."""

import base64
import hashlib

import pytest
from botocore.exceptions import ClientError

from src.evidence import (
    write_local_evidence,
    write_checksum,
)
from src.storage import upload_evidence


@pytest.fixture
def evidence_path(tmp_path):
    """Create synthetic evidence and its checksum."""

    document = {
        "run_id": "synthetic-storage-test",
        "schema_version": "1.0",
        "results": [
            {
                "control_id": "TEST-01",
                "status": "PASS",
            }
        ],
    }

    path = write_local_evidence(
        document,
        tmp_path,
    )

    write_checksum(path)

    return path


@pytest.fixture
def upload_parameters(config, evidence_path):
    """Define the expected secure S3 request."""

    content = evidence_path.read_bytes()

    digest = hashlib.sha256(content).hexdigest()

    checksum = base64.b64encode(
        hashlib.sha256(content).digest()
    ).decode("ascii")

    return {
        "Bucket": config.evidence_bucket,
        "Key": f"runs/{evidence_path.name}",
        "Body": content,
        "ContentType": "application/json",
        "ServerSideEncryption": "AES256",
        "ChecksumAlgorithm": "SHA256",
        "ChecksumSHA256": checksum,
        "IfNoneMatch": "*",
        "ExpectedBucketOwner": config.account_id,
        "Metadata": {
            "sha256": digest,
        },
    }


def test_successful_upload(
    aws_factory,
    config,
    evidence_path,
    upload_parameters,
):
    """Valid evidence must upload with all security parameters."""

    aws, stubber = aws_factory("s3")

    stubber.add_response(
        "put_object",
        {
            "ChecksumSHA256": (
                upload_parameters["ChecksumSHA256"]
            ),
            "VersionId": "synthetic-version-001",
            "ServerSideEncryption": "AES256",
        },
        upload_parameters,
    )

    result = upload_evidence(
        aws,
        config,
        evidence_path,
    )

    assert result["bucket"] == config.evidence_bucket

    assert result["key"] == (
        upload_parameters["Key"]
    )

    assert result["sha256"] == (
        upload_parameters["Metadata"]["sha256"]
    )

    assert result["version_id"] == (
        "synthetic-version-001"
    )

    assert result["checksum_verified"] is True


def test_reject_modified_evidence(
    aws_factory,
    config,
    evidence_path,
):
    """Corrupted evidence must not reach S3."""

    aws, _ = aws_factory("s3")

    evidence_path.write_bytes(
        evidence_path.read_bytes() + b"\n"
    )

    with pytest.raises(
        ValueError,
        match="Evidence integrity verification failed",
    ):
        upload_evidence(
            aws,
            config,
            evidence_path,
        )

    aws.get.assert_not_called()


def test_reject_modified_checksum(
    aws_factory,
    config,
    evidence_path,
):
    aws, _ = aws_factory("s3")

    checksum_path = evidence_path.with_suffix(
        ".json.sha256"
    )

    checksum_path.write_text(
        f"{'0' * 64}  {evidence_path.name}\n"
    )

    with pytest.raises(ValueError):
        upload_evidence(
            aws,
            config,
            evidence_path,
        )

    aws.get.assert_not_called()


def test_missing_checksum(
    aws_factory,
    config,
    evidence_path,
):
    aws, _ = aws_factory("s3")

    evidence_path.with_suffix(
        ".json.sha256"
    ).unlink()

    with pytest.raises(FileNotFoundError):
        upload_evidence(
            aws,
            config,
            evidence_path,
        )

    aws.get.assert_not_called()


def test_missing_evidence(
    aws_factory,
    config,
    evidence_path,
):
    aws, _ = aws_factory("s3")

    evidence_path.unlink()

    with pytest.raises(FileNotFoundError):
        upload_evidence(
            aws,
            config,
            evidence_path,
        )

    aws.get.assert_not_called()


@pytest.mark.parametrize(
    "error_code,http_status",
    [
        ("AccessDenied", 403),
        ("PreconditionFailed", 412),
        ("ConditionalRequestConflict", 409),
        ("BadDigest", 400),
        ("NoSuchBucket", 404),
        ("ServiceUnavailable", 503),
    ],
)
def test_s3_upload_failure(
    aws_factory,
    config,
    evidence_path,
    upload_parameters,
    error_code,
    http_status,
):
    """AWS failures must never be reported as successful uploads."""

    aws, stubber = aws_factory("s3")

    stubber.add_client_error(
        "put_object",
        service_error_code=error_code,
        service_message="Synthetic S3 failure",
        http_status_code=http_status,
        expected_params=upload_parameters,
    )

    with pytest.raises(ClientError) as exc:
        upload_evidence(
            aws,
            config,
            evidence_path,
        )

    assert exc.value.response["Error"]["Code"] == (
        error_code
    )


@pytest.mark.parametrize(
    "response",
    [
        {},
        {
            "ChecksumSHA256": (
                "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
                "AAAAAAAAAAA="
            )
        },
    ],
)
def test_reject_unverified_s3_response(
    aws_factory,
    config,
    evidence_path,
    upload_parameters,
    response,
):
    """Missing or incorrect server checksums must fail verification."""

    aws, stubber = aws_factory("s3")

    stubber.add_response(
        "put_object",
        response,
        upload_parameters,
    )

    with pytest.raises(
        RuntimeError,
        match="S3 checksum confirmation failed",
    ):
        upload_evidence(
            aws,
            config,
            evidence_path,
        )
