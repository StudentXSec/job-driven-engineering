
"""Unit tests for evidence generation and integrity."""

import json
from datetime import datetime, timezone

import pytest

from src.evidence import (
    build_evidence,
    calculate_sha256,
    generate_run_id,
    serialize_evidence,
    utc_now,
    verify_evidence,
    write_checksum,
    write_local_evidence,
)
from src.models import ControlResult, Status


@pytest.fixture
def evidence_document():
    """Synthetic evidence with no real AWS information."""

    return {
        "schema_version": "1.0",
        "run_id": "synthetic-test-run",
        "summary": {
            "passed": 1,
            "failed": 0,
            "errors": 0,
        },
        "results": [
            {
                "control_id": "TEST-01",
                "status": "PASS",
            }
        ],
    }


@pytest.fixture
def evidence_pair(tmp_path, evidence_document):
    """Create an isolated evidence and checksum pair."""

    evidence_path = write_local_evidence(
        evidence_document,
        tmp_path,
    )

    checksum_path = write_checksum(evidence_path)

    return evidence_path, checksum_path


def test_sha256_known_digest():
    """Validate hashing against a known SHA-256 value."""

    expected = (
        "ba7816bf8f01cfea414140de5dae2223"
        "b00361a396177a9cb410ff61f20015ad"
    )

    assert calculate_sha256(b"abc") == expected


def test_sha256_different_content():
    assert calculate_sha256(b"original") != (
        calculate_sha256(b"modified")
    )


def test_unique_run_ids():
    run_ids = {
        generate_run_id()
        for _ in range(100)
    }

    assert len(run_ids) == 100


def test_utc_timestamp():
    timestamp = datetime.fromisoformat(utc_now())

    assert timestamp.utcoffset() == (
        timezone.utc.utcoffset(timestamp)
    )


def test_deterministic_serialization():
    first = {"b": 2, "a": 1}
    second = {"a": 1, "b": 2}

    assert serialize_evidence(first) == (
        serialize_evidence(second)
    )


def test_serialization_round_trip(evidence_document):
    serialized = serialize_evidence(
        evidence_document
    )

    assert isinstance(serialized, bytes)

    assert json.loads(serialized) == (
        evidence_document
    )


def test_reject_nonfinite_json():
    with pytest.raises(ValueError):
        serialize_evidence({"value": float("nan")})


def test_build_evidence(config):
    result = ControlResult(
        control_id="TEST-01",
        title="Synthetic control",
        service="IAM",
        resource=config.account_id,
        status=Status.PASS,
        message="Synthetic control passed",
    )

    started_at = utc_now()
    run_id = generate_run_id()

    document = build_evidence(
        config=config,
        results=[result],
        run_id=run_id,
        started_at=started_at,
    )

    assert document["run_id"] == run_id
    assert document["started_at"] == started_at
    assert document["schema_version"] == "1.0"
    assert document["scope"]["account_id"] == (
        config.account_id
    )

    assert document["summary"]["passed"] == 1
    assert document["summary"]["failed"] == 0
    assert document["results"][0]["status"] == "PASS"

    assert datetime.fromisoformat(
        document["completed_at"]
    ) >= datetime.fromisoformat(started_at)


def test_write_local_evidence(
    tmp_path,
    evidence_document,
):
    output_dir = tmp_path / "raw"

    path = write_local_evidence(
        evidence_document,
        output_dir,
    )

    assert path.exists()
    assert path.suffix == ".json"

    assert json.loads(path.read_bytes()) == (
        evidence_document
    )


def test_prevent_evidence_overwrite(
    tmp_path,
    evidence_document,
):
    path = write_local_evidence(
        evidence_document,
        tmp_path,
    )

    original = path.read_bytes()

    with pytest.raises(FileExistsError):
        write_local_evidence(
            evidence_document,
            tmp_path,
        )

    assert path.read_bytes() == original


def test_checksum_format(evidence_pair):
    evidence_path, checksum_path = evidence_pair

    expected_digest = calculate_sha256(
        evidence_path.read_bytes()
    )

    assert checksum_path.read_text() == (
        f"{expected_digest}  {evidence_path.name}\n"
    )


def test_prevent_checksum_overwrite(evidence_pair):
    evidence_path, checksum_path = evidence_pair

    original = checksum_path.read_bytes()

    with pytest.raises(FileExistsError):
        write_checksum(evidence_path)

    assert checksum_path.read_bytes() == original


def test_valid_evidence(evidence_pair):
    evidence_path, _ = evidence_pair

    assert verify_evidence(evidence_path) is True


def test_detect_modified_evidence(evidence_pair):
    evidence_path, _ = evidence_pair

    document = json.loads(
        evidence_path.read_bytes()
    )

    document["results"][0]["status"] = "FAIL"

    evidence_path.write_bytes(
        serialize_evidence(document)
    )

    assert verify_evidence(evidence_path) is False


def test_detect_modified_checksum(evidence_pair):
    evidence_path, checksum_path = evidence_pair

    checksum_path.write_text(
        f"{'0' * 64}  {evidence_path.name}\n"
    )

    assert verify_evidence(evidence_path) is False


def test_missing_checksum(evidence_pair):
    evidence_path, checksum_path = evidence_pair

    checksum_path.unlink()

    assert verify_evidence(evidence_path) is False


def test_missing_evidence(evidence_pair):
    evidence_path, _ = evidence_pair

    evidence_path.unlink()

    assert verify_evidence(evidence_path) is False


@pytest.mark.parametrize(
    "invalid_checksum",
    [
        "",
        "invalid",
        "abc123  synthetic-test-run.json",
        f"{'z' * 64}  synthetic-test-run.json",
    ],
)
def test_malformed_checksum(
    evidence_pair,
    invalid_checksum,
):
    evidence_path, checksum_path = evidence_pair

    checksum_path.write_text(invalid_checksum)

    assert verify_evidence(evidence_path) is False


def test_checksum_filename_mismatch(evidence_pair):
    evidence_path, checksum_path = evidence_pair

    digest = calculate_sha256(
        evidence_path.read_bytes()
    )

    checksum_path.write_text(
        f"{digest}  different-file.json\n"
    )

    assert verify_evidence(evidence_path) is False


def test_detect_byte_level_changes(evidence_pair):
    evidence_path, _ = evidence_pair

    original = evidence_path.read_bytes()

    evidence_path.write_bytes(original + b"\n")

    assert verify_evidence(evidence_path) is False
