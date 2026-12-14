"""Regression tests for historical assessment reporting."""

import base64
import copy
import csv
import hashlib
import io
import json
from unittest.mock import MagicMock

import pytest

from src.history import (
    EXPECTED_CONTROLS,
    aggregate_history,
    format_pass_rate,
    render_history_markdown,
    validate_assessment,
    write_history_reports,
)
from src.history_main import retrieve_verified_evidence


ACCOUNT = "123456789012"
BUCKET = "synthetic-evidence-bucket"

RUN_ID = "20261213T120000Z-" + "a" * 32
SECOND_RUN_ID = "20261213T130000Z-" + "b" * 32


@pytest.fixture
def assessment():
    """Generate synthetic evidence matching the lab baseline."""

    results = []

    for control_id in sorted(EXPECTED_CONTROLS):
        resources = (
            [
                "synthetic-evidence-bucket",
                "synthetic-test-bucket",
                "synthetic-cloudtrail-bucket",
            ]
            if control_id.startswith("S3-")
            else [ACCOUNT]
        )

        for resource in resources:
            results.append({
                "control_id": control_id,
                "resource": resource,
                "status": "PASS",
                "message": "Sensitive internal message",
                "evidence": {"internal_identifier": ACCOUNT},
            })

    return {
        "schema_version": "1.0",
        "run_id": RUN_ID,
        "started_at": "2026-12-13T12:00:00+00:00",
        "completed_at": "2026-12-13T12:00:05+00:00",
        "scope": {"account_id": ACCOUNT},
        "results": results,
    }


def test_healthy_assessment(assessment):
    record = validate_assessment(assessment)

    assert record.controls == 10
    assert record.evaluations == 18
    assert record.passed == 18
    assert record.failed == 0
    assert record.errors == 0
    assert record.pass_rate == 100.0
    assert record.outcome == "PASS"


def test_failed_control(assessment):
    assessment["results"][0]["status"] = "FAIL"

    record = validate_assessment(assessment)

    assert record.passed == 17
    assert record.failed == 1
    assert record.pass_rate == 94.44
    assert record.outcome == "FINDINGS DETECTED"


def test_evaluation_error(assessment):
    assessment["results"][0]["status"] = "ERROR"

    record = validate_assessment(assessment)

    assert record.errors == 1
    assert record.pass_rate == 94.44
    assert record.outcome == "ERROR"


def test_error_takes_precedence(assessment):
    assessment["results"][0]["status"] = "FAIL"
    assessment["results"][1]["status"] = "ERROR"

    assert validate_assessment(assessment).outcome == "ERROR"


def test_not_applicable_excluded(assessment):
    assessment["results"][0]["status"] = "N/A"

    record = validate_assessment(assessment)

    assert record.not_applicable == 1
    assert record.pass_rate == 100.0


def test_all_not_applicable(assessment):
    for result in assessment["results"]:
        result["status"] = "N/A"

    record = validate_assessment(assessment)

    assert record.pass_rate is None
    assert record.outcome == "NOT ASSESSED"


def test_unsupported_schema(assessment):
    assessment["schema_version"] = "2.0"

    with pytest.raises(ValueError):
        validate_assessment(assessment)


def test_invalid_run_id(assessment):
    assessment["run_id"] = "invalid"

    with pytest.raises(ValueError):
        validate_assessment(assessment)


def test_missing_evaluation(assessment):
    assessment["results"].pop()

    with pytest.raises(ValueError):
        validate_assessment(assessment)


def test_unexpected_control(assessment):
    assessment["results"][0]["control_id"] = "UNKNOWN"

    with pytest.raises(ValueError):
        validate_assessment(assessment)


def test_invalid_status(assessment):
    assessment["results"][0]["status"] = "UNKNOWN"

    with pytest.raises(ValueError):
        validate_assessment(assessment)


def test_duplicate_resource_evaluation(assessment):
    results = [
        result for result in assessment["results"]
        if result["control_id"] == "S3-03"
    ]

    results[1]["resource"] = results[0]["resource"]

    with pytest.raises(ValueError):
        validate_assessment(assessment)


def test_invalid_resource(assessment):
    assessment["results"][0]["resource"] = ""

    with pytest.raises(ValueError):
        validate_assessment(assessment)


def test_invalid_chronology(assessment):
    assessment["completed_at"] = "2026-12-12T12:00:00+00:00"

    with pytest.raises(ValueError):
        validate_assessment(assessment)


def test_timezone_required(assessment):
    assessment["completed_at"] = "2026-12-13T12:00:05"

    with pytest.raises(ValueError):
        validate_assessment(assessment)


def test_duplicate_assessment(assessment):
    with pytest.raises(ValueError):
        aggregate_history([assessment, assessment])


def test_chronological_sorting(assessment):
    later = copy.deepcopy(assessment)

    later["run_id"] = SECOND_RUN_ID
    later["started_at"] = "2026-12-13T13:00:00+00:00"
    later["completed_at"] = "2026-12-13T13:00:05+00:00"

    records = aggregate_history([later, assessment])

    assert records[0].run_id == RUN_ID
    assert records[1].run_id == SECOND_RUN_ID


def test_stored_summary_not_trusted(assessment):
    assessment["summary"] = {"passed": 999}

    assert validate_assessment(assessment).passed == 18


def test_pass_rate_formatting():
    assert format_pass_rate(100.0) == "100.00%"
    assert format_pass_rate(94.44) == "94.44%"
    assert format_pass_rate(None) == "N/A"


def test_markdown_sanitization(assessment):
    report = render_history_markdown(
        aggregate_history([assessment])
    )

    assert ACCOUNT not in report
    assert BUCKET not in report
    assert "Sensitive internal message" not in report
    assert "100.00%" in report


def test_markdown_findings(assessment):
    assessment["results"][0]["status"] = "FAIL"

    report = render_history_markdown(
        aggregate_history([assessment])
    )

    assert "FINDINGS DETECTED" in report
    assert assessment["results"][0]["control_id"] in report


def test_write_reports(assessment, tmp_path):
    records = aggregate_history([assessment])

    markdown_path, csv_path = write_history_reports(
        records, tmp_path
    )

    assert markdown_path.exists()
    assert csv_path.exists()

    with csv_path.open(newline="", encoding="utf-8") as file:
        rows = list(csv.DictReader(file))

    assert len(rows) == 1
    assert rows[0]["passed"] == "18"
    assert rows[0]["outcome"] == "PASS"
    assert ACCOUNT not in csv_path.read_text()
    assert BUCKET not in csv_path.read_text()


def mock_s3(document):
    """Create a simulated S3 evidence retrieval client."""

    body = json.dumps(document).encode("utf-8")
    digest = hashlib.sha256(body)

    client = MagicMock()
    paginator = client.get_paginator.return_value

    paginator.paginate.return_value = [
        {
            "Contents": [
                {"Key": f"runs/{document['run_id']}.json"}
            ]
        }
    ]

    client.head_object.return_value = {
        "VersionId": "synthetic-version",
        "ContentLength": len(body),
        "ServerSideEncryption": "AES256",
        "Metadata": {"sha256": digest.hexdigest()},
        "ChecksumSHA256": base64.b64encode(
            digest.digest()
        ).decode("ascii"),
    }

    client.get_object.return_value = {
        "Body": io.BytesIO(body)
    }

    return client


def test_verified_evidence_retrieval(assessment):
    client = mock_s3(assessment)

    documents = retrieve_verified_evidence(
        client, BUCKET, ACCOUNT
    )

    assert documents == [assessment]

    client.get_object.assert_called_once_with(
        Bucket=BUCKET,
        Key=f"runs/{RUN_ID}.json",
        VersionId="synthetic-version",
        ChecksumMode="ENABLED",
        ExpectedBucketOwner=ACCOUNT,
    )


def test_corrupted_metadata_checksum(assessment):
    client = mock_s3(assessment)

    client.head_object.return_value["Metadata"]["sha256"] = (
        "0" * 64
    )

    with pytest.raises(ValueError, match="metadata mismatch"):
        retrieve_verified_evidence(client, BUCKET, ACCOUNT)


def test_corrupted_s3_checksum(assessment):
    client = mock_s3(assessment)

    client.head_object.return_value["ChecksumSHA256"] = (
        "invalid"
    )

    with pytest.raises(ValueError, match="checksum mismatch"):
        retrieve_verified_evidence(client, BUCKET, ACCOUNT)


def test_corrupted_content(assessment):
    client = mock_s3(assessment)

    client.get_object.return_value["Body"] = io.BytesIO(
        b"corrupted"
    )

    with pytest.raises(ValueError, match="length mismatch"):
        retrieve_verified_evidence(client, BUCKET, ACCOUNT)


def test_missing_version(assessment):
    client = mock_s3(assessment)

    client.head_object.return_value.pop("VersionId")

    with pytest.raises(ValueError, match="not versioned"):
        retrieve_verified_evidence(client, BUCKET, ACCOUNT)


def test_unexpected_encryption(assessment):
    client = mock_s3(assessment)

    client.head_object.return_value[
        "ServerSideEncryption"
    ] = "unexpected"

    with pytest.raises(ValueError, match="encryption"):
        retrieve_verified_evidence(client, BUCKET, ACCOUNT)


def test_account_scope_mismatch(assessment):
    assessment["scope"]["account_id"] = "999999999999"
    client = mock_s3(assessment)

    with pytest.raises(ValueError, match="account scope"):
        retrieve_verified_evidence(client, BUCKET, ACCOUNT)


def test_run_identity_mismatch(assessment):
    client = mock_s3(assessment)

    client.get_paginator.return_value.paginate.return_value = [
        {"Contents": [{"Key": f"runs/{SECOND_RUN_ID}.json"}]}
    ]

    with pytest.raises(ValueError, match="run identity"):
        retrieve_verified_evidence(client, BUCKET, ACCOUNT)


def test_empty_evidence_storage(assessment):
    client = mock_s3(assessment)

    client.get_paginator.return_value.paginate.return_value = [
        {}
    ]

    with pytest.raises(ValueError, match="No assessment"):
        retrieve_verified_evidence(client, BUCKET, ACCOUNT)


def test_invalid_object_name(assessment):
    client = mock_s3(assessment)

    client.get_paginator.return_value.paginate.return_value = [
        {"Contents": [{"Key": "runs/invalid.json"}]}
    ]

    with pytest.raises(ValueError, match="object name"):
        retrieve_verified_evidence(client, BUCKET, ACCOUNT)


def test_paginated_evidence(assessment):
    later = copy.deepcopy(assessment)

    later["run_id"] = SECOND_RUN_ID
    later["started_at"] = "2026-12-13T13:00:00+00:00"
    later["completed_at"] = "2026-12-13T13:00:05+00:00"

    client = mock_s3(assessment)
    second = mock_s3(later)

    client.get_paginator.return_value.paginate.return_value = [
        {"Contents": [{"Key": f"runs/{RUN_ID}.json"}]},
        {"Contents": [{"Key": f"runs/{SECOND_RUN_ID}.json"}]},
    ]

    client.head_object.side_effect = [
        client.head_object.return_value,
        second.head_object.return_value,
    ]

    client.get_object.side_effect = [
        client.get_object.return_value,
        second.get_object.return_value,
    ]

    documents = retrieve_verified_evidence(
        client, BUCKET, ACCOUNT
    )

    assert len(documents) == 2
    assert documents[0]["run_id"] == RUN_ID
    assert documents[1]["run_id"] == SECOND_RUN_ID
