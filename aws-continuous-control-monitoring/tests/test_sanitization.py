"""Regression tests for publication-safe evidence sanitization."""

import copy
import hashlib
import json

import pytest

from src.sanitization import (
    BUCKET_ALIASES,
    CONTROL_TITLES,
    SAMPLE_NAMES,
    build_bucket_aliases,
    calculate_summary,
    generate_samples,
    normalize_timestamp,
    sanitize_document,
    serialize_sample,
)


@pytest.fixture
def source_document():
    """Construct fictional operational evidence."""

    account = "123456789012"
    region = "us-east-1"
    trail = "private-test-trail"

    buckets = [
        "private-evidence-bucket",
        "private-test-bucket",
        "private-cloudtrail-bucket",
    ]

    started = "2026-01-01T12:00:00+00:00"
    evaluated = "2026-01-01T12:00:01+00:00"
    completed = "2026-01-01T12:00:02+00:00"

    results = []

    for control_id, title in CONTROL_TITLES.items():
        if control_id.startswith("S3-"):
            resources = buckets
            service = "S3"

        elif control_id.startswith("IAM-"):
            resources = [account]
            service = "IAM"

        elif control_id == "LOG-01":
            resources = [trail]
            service = "CloudTrail"

        else:
            resources = [region]
            service = "EC2"

        for resource in resources:
            status = (
                "FAIL"
                if control_id in {"IAM-03", "EC2-01"}
                else "PASS"
            )

            results.append({
                "control_id": control_id,
                "title": title,
                "service": service,
                "resource": resource,
                "status": status,
                "evaluated_at": evaluated,
                "message": "PRIVATE_MESSAGE_SENTINEL",
                "remediation": "PRIVATE_REMEDIATION_SENTINEL",
                "evidence": {
                    "secret": "PRIVATE_EVIDENCE_SENTINEL",
                    "account": account,
                },
            })

    return {
        "schema_version": "1.0",
        "run_id": "PRIVATE_RUN_IDENTIFIER",
        "project": "PRIVATE_PROJECT_SENTINEL",
        "environment": "PRIVATE_ENVIRONMENT_SENTINEL",
        "started_at": started,
        "completed_at": completed,
        "scope": {
            "account_id": account,
            "region": region,
            "cloudtrail_name": trail,
            "monitored_buckets": buckets,
        },
        "summary": calculate_summary(results),
        "results": results,
    }


@pytest.fixture
def source_directory(tmp_path, source_document):
    """Create four fictional source assessment files."""

    directory = tmp_path / "private"
    directory.mkdir()

    for name in SAMPLE_NAMES:
        path = directory / f"{name}.json"

        path.write_text(
            json.dumps(source_document),
            encoding="utf-8",
        )

    return directory


def test_sanitized_schema(source_document):
    result = sanitize_document(
        source_document,
        "baseline",
    )

    assert result["schema_version"] == "portfolio-sample-1.0"
    assert result["evidence_type"] == "sanitized_derivative"
    assert result["sample_id"] == "ccm-sample-baseline"


def test_control_inventory_preserved(source_document):
    result = sanitize_document(
        source_document,
        "baseline",
    )

    assert len(result["results"]) == 18

    assert {
        item["control_id"]
        for item in result["results"]
    } == set(CONTROL_TITLES)


def test_summary_preserved(source_document):
    result = sanitize_document(
        source_document,
        "baseline",
    )

    assert result["summary"] == source_document["summary"]
    assert result["summary"]["passed"] == 16
    assert result["summary"]["failed"] == 2
    assert result["summary"]["pass_rate"] == 88.89


def test_outcomes_preserved(source_document):
    result = sanitize_document(
        source_document,
        "baseline",
    )

    original = [
        (item["control_id"], item["status"])
        for item in source_document["results"]
    ]

    sanitized = [
        (item["control_id"], item["status"])
        for item in result["results"]
    ]

    assert original == sanitized


def test_timestamps_preserved(source_document):
    result = sanitize_document(
        source_document,
        "baseline",
    )

    assert result["started_at"] == source_document["started_at"]

    assert (
        result["completed_at"]
        == source_document["completed_at"]
    )

    assert [
        item["evaluated_at"]
        for item in result["results"]
    ] == [
        item["evaluated_at"]
        for item in source_document["results"]
    ]


def test_source_document_not_modified(source_document):
    original = copy.deepcopy(source_document)

    sanitize_document(source_document, "baseline")

    assert source_document == original


@pytest.mark.parametrize("sensitive_value", [
    "123456789012",
    "us-east-1",
    "private-test-trail",
    "private-evidence-bucket",
    "private-test-bucket",
    "private-cloudtrail-bucket",
    "PRIVATE_MESSAGE_SENTINEL",
    "PRIVATE_REMEDIATION_SENTINEL",
    "PRIVATE_EVIDENCE_SENTINEL",
    "PRIVATE_RUN_IDENTIFIER",
    "PRIVATE_PROJECT_SENTINEL",
    "PRIVATE_ENVIRONMENT_SENTINEL",
])
def test_sensitive_values_excluded(
    source_document,
    sensitive_value,
):
    result = sanitize_document(
        source_document,
        "baseline",
    )

    serialized = serialize_sample(result).decode("utf-8")

    assert sensitive_value not in serialized


def test_unknown_fields_excluded(source_document):
    source_document["unexpected"] = "TOP_LEVEL_SENTINEL"

    source_document["scope"]["unexpected"] = (
        "SCOPE_SENTINEL"
    )

    source_document["results"][0]["unexpected"] = (
        "RESULT_SENTINEL"
    )

    source_document["results"][0]["title"] = (
        "TITLE_SENTINEL"
    )

    source_document["results"][0]["service"] = (
        "SERVICE_SENTINEL"
    )

    serialized = serialize_sample(
        sanitize_document(source_document, "baseline")
    ).decode("utf-8")

    for sentinel in (
        "TOP_LEVEL_SENTINEL",
        "SCOPE_SENTINEL",
        "RESULT_SENTINEL",
        "TITLE_SENTINEL",
        "SERVICE_SENTINEL",
    ):
        assert sentinel not in serialized


def test_result_fields_allowlisted(source_document):
    result = sanitize_document(
        source_document,
        "baseline",
    )

    expected_fields = {
        "control_id",
        "title",
        "service",
        "resource",
        "status",
        "evaluated_at",
    }

    for item in result["results"]:
        assert set(item) == expected_fields


def test_bucket_alias_mapping(source_document):
    aliases = build_bucket_aliases(
        source_document["scope"]
    )

    assert list(aliases.values()) == list(BUCKET_ALIASES)


def test_test_bucket_failure_alias(source_document):
    for item in source_document["results"]:
        item["status"] = "PASS"

        if (
            item["control_id"] == "S3-03"
            and item["resource"] == "private-test-bucket"
        ):
            item["status"] = "FAIL"

    source_document["summary"] = calculate_summary(
        source_document["results"]
    )

    result = sanitize_document(
        source_document,
        "controlled-failure",
    )

    failures = [
        item for item in result["results"]
        if item["status"] == "FAIL"
    ]

    assert len(failures) == 1
    assert failures[0]["control_id"] == "S3-03"
    assert failures[0]["resource"] == "sample-test-bucket"


def test_duplicate_buckets_rejected(source_document):
    source_document["scope"]["monitored_buckets"] = [
        "duplicate",
        "duplicate",
        "another",
    ]

    with pytest.raises(ValueError):
        sanitize_document(source_document, "baseline")


def test_missing_bucket_rejected(source_document):
    source_document["scope"]["monitored_buckets"].pop()

    with pytest.raises(ValueError):
        sanitize_document(source_document, "baseline")


def test_unknown_control_rejected(source_document):
    source_document["results"][0]["control_id"] = "UNKNOWN"

    with pytest.raises(ValueError):
        sanitize_document(source_document, "baseline")


def test_unknown_status_rejected(source_document):
    source_document["results"][0]["status"] = "UNKNOWN"

    with pytest.raises(ValueError):
        sanitize_document(source_document, "baseline")


@pytest.mark.parametrize("control_id", [
    "IAM-01",
    "LOG-01",
    "S3-01",
    "NET-01",
    "EC2-01",
])
def test_unexpected_resource_rejected(
    source_document,
    control_id,
):
    for item in source_document["results"]:
        if item["control_id"] == control_id:
            item["resource"] = "unexpected-resource"
            break

    with pytest.raises(ValueError):
        sanitize_document(source_document, "baseline")


def test_missing_evaluation_rejected(source_document):
    source_document["results"].pop()

    with pytest.raises(ValueError):
        sanitize_document(source_document, "baseline")


def test_duplicate_evaluation_rejected(source_document):
    source_document["results"].append(
        copy.deepcopy(source_document["results"][0])
    )

    with pytest.raises(ValueError):
        sanitize_document(source_document, "baseline")


def test_duplicate_resource_rejected(source_document):
    evaluations = [
        item
        for item in source_document["results"]
        if item["control_id"] == "S3-01"
    ]

    evaluations[1]["resource"] = evaluations[0]["resource"]

    with pytest.raises(ValueError):
        sanitize_document(source_document, "baseline")


def test_summary_mismatch_rejected(source_document):
    source_document["summary"]["passed"] = 18

    with pytest.raises(ValueError):
        sanitize_document(source_document, "baseline")


def test_unsupported_schema_rejected(source_document):
    source_document["schema_version"] = "99.0"

    with pytest.raises(ValueError):
        sanitize_document(source_document, "baseline")


def test_unknown_sample_name_rejected(source_document):
    with pytest.raises(ValueError):
        sanitize_document(source_document, "unknown")


def test_naive_timestamp_rejected():
    with pytest.raises(ValueError):
        normalize_timestamp("2026-01-01T12:00:00")


def test_invalid_timestamp_rejected():
    with pytest.raises(ValueError):
        normalize_timestamp("invalid-timestamp")


def test_timestamp_normalized_to_utc():
    assert normalize_timestamp(
        "2026-01-01T06:00:00-06:00"
    ) == "2026-01-01T12:00:00+00:00"


def test_invalid_chronology_rejected(source_document):
    source_document["completed_at"] = (
        "2025-12-31T12:00:00+00:00"
    )

    with pytest.raises(ValueError):
        sanitize_document(source_document, "baseline")


def test_evaluation_outside_run_rejected(source_document):
    source_document["results"][0]["evaluated_at"] = (
        "2026-01-02T12:00:00+00:00"
    )

    with pytest.raises(ValueError):
        sanitize_document(source_document, "baseline")


def test_deterministic_serialization(source_document):
    first = serialize_sample(
        sanitize_document(source_document, "baseline")
    )

    second = serialize_sample(
        sanitize_document(source_document, "baseline")
    )

    assert first == second


def test_provenance_label(source_document):
    result = sanitize_document(
        source_document,
        "baseline",
    )

    assert result["evidence_type"] == "sanitized_derivative"

    assert result["provenance"][
        "resource_identifiers_replaced"
    ] is True

    assert result["provenance"][
        "raw_observations_excluded"
    ] is True

    assert result["provenance"][
        "original_checksum_excluded"
    ] is True


def test_summary_handles_errors_and_na():
    results = [
        {"control_id": "IAM-01", "status": "PASS"},
        {"control_id": "IAM-02", "status": "FAIL"},
        {"control_id": "IAM-03", "status": "ERROR"},
        {"control_id": "EC2-01", "status": "N/A"},
    ]

    summary = calculate_summary(results)

    assert summary["passed"] == 1
    assert summary["failed"] == 1
    assert summary["errors"] == 1
    assert summary["not_applicable"] == 1
    assert summary["pass_rate"] == 33.33


def test_summary_handles_all_na():
    summary = calculate_summary([
        {"control_id": "IAM-01", "status": "N/A"},
    ])

    assert summary["pass_rate"] == 0.0


def test_generate_four_samples(
    source_directory,
    tmp_path,
):
    output = tmp_path / "public"

    count = generate_samples(
        source_directory,
        output,
    )

    assert count == 4
    assert len(list(output.glob("*.json"))) == 4
    assert len(list(output.glob("*.sha256"))) == 4


def test_generated_checksums(
    source_directory,
    tmp_path,
):
    output = tmp_path / "public"

    generate_samples(source_directory, output)

    for name in SAMPLE_NAMES:
        filename = f"{name}.json"

        payload = (output / filename).read_bytes()

        checksum = (
            output / f"{filename}.sha256"
        ).read_text()

        expected = hashlib.sha256(payload).hexdigest()

        assert checksum == f"{expected}  {filename}\n"


def test_original_files_unchanged(
    source_directory,
    tmp_path,
):
    original = {
        path.name: path.read_bytes()
        for path in source_directory.glob("*.json")
    }

    generate_samples(
        source_directory,
        tmp_path / "public",
    )

    current = {
        path.name: path.read_bytes()
        for path in source_directory.glob("*.json")
    }

    assert current == original


def test_existing_output_not_overwritten(
    source_directory,
    tmp_path,
):
    output = tmp_path / "public"
    output.mkdir()

    existing = output / "baseline.json"
    existing.write_text("existing-content")

    with pytest.raises(FileExistsError):
        generate_samples(source_directory, output)

    assert existing.read_text() == "existing-content"
    assert len(list(output.iterdir())) == 1


def test_same_directory_rejected(source_directory):
    with pytest.raises(ValueError):
        generate_samples(
            source_directory,
            source_directory,
        )


def test_nested_output_rejected(source_directory):
    with pytest.raises(ValueError):
        generate_samples(
            source_directory,
            source_directory / "public",
        )


def test_invalid_source_prevents_generation(
    source_directory,
    tmp_path,
):
    invalid = source_directory / "terraform-recovery.json"

    invalid.write_text("invalid-json")

    output = tmp_path / "public"

    with pytest.raises(ValueError):
        generate_samples(source_directory, output)

    assert not output.exists()
