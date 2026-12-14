"""Generate publication-safe derivatives of verified CCM evidence."""

import hashlib
import json
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path


SAMPLE_NAMES = (
    "baseline",
    "post-remediation",
    "controlled-failure",
    "terraform-recovery",
)

CONTROL_TITLES = {
    "IAM-01": "Root account MFA enabled",
    "IAM-02": "No root access keys",
    "IAM-03": "IAM password policy baseline",
    "LOG-01": "CloudTrail actively logging",
    "S3-01": "S3 public access blocked",
    "S3-02": "S3 default encryption enabled",
    "S3-03": "S3 versioning enabled",
    "S3-04": "S3 insecure transport denied",
    "NET-01": "No unrestricted SSH or RDP ingress",
    "EC2-01": "EBS encryption by default",
}

VALID_STATUSES = {"PASS", "FAIL", "ERROR", "N/A"}

BUCKET_ALIASES = (
    "sample-evidence-bucket",
    "sample-test-bucket",
    "sample-cloudtrail-bucket",
)


def normalize_timestamp(value):
    """Validate and normalize a timestamp to UTC."""

    if not isinstance(value, str):
        raise ValueError("Invalid timestamp type")

    timestamp = datetime.fromisoformat(value)

    if timestamp.tzinfo is None:
        raise ValueError("Timestamp must include timezone")

    return timestamp.astimezone(timezone.utc).isoformat()


def build_bucket_aliases(scope):
    """Map original bucket identifiers to fixed public aliases."""

    buckets = scope["monitored_buckets"]

    if not isinstance(buckets, list) or len(buckets) != 3:
        raise ValueError("Expected exactly three monitored buckets")

    if any(
        not isinstance(bucket, str) or not bucket
        for bucket in buckets
    ):
        raise ValueError("Invalid monitored bucket identifier")

    if len(set(buckets)) != 3:
        raise ValueError("Duplicate monitored bucket identifiers")

    return dict(zip(buckets, BUCKET_ALIASES))


def sanitize_result(result, scope, bucket_aliases):
    """Extract only approved control evaluation fields."""

    control_id = result["control_id"]
    status = result["status"]
    resource = result["resource"]

    if control_id not in CONTROL_TITLES:
        raise ValueError("Unexpected control identifier")

    if status not in VALID_STATUSES:
        raise ValueError("Unexpected evaluation status")

    if control_id.startswith("S3-"):
        if resource not in bucket_aliases:
            raise ValueError("Unexpected S3 resource")

        resource_alias = bucket_aliases[resource]
        service = "S3"

    elif control_id.startswith("IAM-"):
        if resource != scope["account_id"]:
            raise ValueError("Unexpected IAM resource")

        resource_alias = "sample-aws-account"
        service = "IAM"

    elif control_id == "LOG-01":
        if resource != scope["cloudtrail_name"]:
            raise ValueError("Unexpected CloudTrail resource")

        resource_alias = "sample-monitoring-trail"
        service = "CloudTrail"

    else:
        if resource != scope["region"]:
            raise ValueError("Unexpected regional resource")

        resource_alias = "sample-aws-region"
        service = "EC2"

    return {
        "control_id": control_id,
        "title": CONTROL_TITLES[control_id],
        "service": service,
        "resource": resource_alias,
        "status": status,
        "evaluated_at": normalize_timestamp(
            result["evaluated_at"]
        ),
    }


def calculate_summary(results):
    """Recalculate assessment statistics from sanitized results."""

    counts = Counter(result["status"] for result in results)

    passed = counts["PASS"]
    failed = counts["FAIL"]
    errors = counts["ERROR"]
    not_applicable = counts["N/A"]

    assessed = passed + failed + errors

    pass_rate = (
        round(passed / assessed * 100, 2)
        if assessed
        else 0.0
    )

    return {
        "total_controls": len(
            {result["control_id"] for result in results}
        ),
        "total_evaluations": len(results),
        "passed": passed,
        "failed": failed,
        "errors": errors,
        "not_applicable": not_applicable,
        "pass_rate": pass_rate,
    }


def validate_inventory(results):
    """Validate control coverage and resource uniqueness."""

    expected = Counter({
        control_id: (
            3 if control_id.startswith("S3-") else 1
        )
        for control_id in CONTROL_TITLES
    })

    actual = Counter(
        result["control_id"] for result in results
    )

    if actual != expected:
        raise ValueError("Unexpected control inventory")

    identities = {
        (result["control_id"], result["resource"])
        for result in results
    }

    if len(identities) != len(results):
        raise ValueError("Duplicate control-resource evaluation")


def sanitize_document(document, sample_name):
    """Create a publication-safe evidence derivative."""

    if sample_name not in SAMPLE_NAMES:
        raise ValueError("Unexpected sample name")

    if document["schema_version"] != "1.0":
        raise ValueError("Unsupported source evidence schema")

    started_at = normalize_timestamp(
        document["started_at"]
    )

    completed_at = normalize_timestamp(
        document["completed_at"]
    )

    start = datetime.fromisoformat(started_at)
    end = datetime.fromisoformat(completed_at)

    if end < start:
        raise ValueError("Invalid assessment chronology")

    scope = document["scope"]
    bucket_aliases = build_bucket_aliases(scope)

    results = [
        sanitize_result(result, scope, bucket_aliases)
        for result in document["results"]
    ]

    validate_inventory(results)

    for result in results:
        evaluated = datetime.fromisoformat(
            result["evaluated_at"]
        )

        if not start <= evaluated <= end:
            raise ValueError("Evaluation timestamp outside run")

    summary = calculate_summary(results)

    for key, value in summary.items():
        if document["summary"].get(key) != value:
            raise ValueError("Source summary mismatch")

    return {
        "schema_version": "portfolio-sample-1.0",
        "evidence_type": "sanitized_derivative",
        "sample_id": f"ccm-sample-{sample_name}",
        "project": "AWS Continuous Control Monitoring",
        "environment": "lab",
        "source_assessment_type": "manual",
        "provenance": {
            "derived_from_actual_assessment": True,
            "resource_identifiers_replaced": True,
            "raw_observations_excluded": True,
            "original_run_identifier_excluded": True,
            "original_checksum_excluded": True,
            "assessment_outcomes_preserved": True,
            "assessment_timestamps_preserved": True,
            "notice": (
                "Publication-safe derivative. "
                "Not original operational evidence."
            ),
        },
        "started_at": started_at,
        "completed_at": completed_at,
        "scope": {
            "account": "sample-aws-account",
            "region": "sample-aws-region",
            "cloudtrail": "sample-monitoring-trail",
            "monitored_buckets": list(BUCKET_ALIASES),
        },
        "summary": summary,
        "results": results,
    }


def serialize_sample(document):
    """Produce deterministic JSON bytes."""

    return (
        json.dumps(
            document,
            indent=2,
            sort_keys=True,
            ensure_ascii=True,
            allow_nan=False,
        )
        + "\n"
    ).encode("utf-8")


def generate_samples(source_directory, output_directory):
    """Generate sanitized samples without modifying originals."""

    source_directory = Path(source_directory).resolve()
    output_directory = Path(output_directory).resolve()

    if (
        source_directory == output_directory
        or source_directory in output_directory.parents
        or output_directory in source_directory.parents
    ):
        raise ValueError("Source and output must remain separate")

    prepared = []

    for sample_name in SAMPLE_NAMES:
        filename = f"{sample_name}.json"

        source = source_directory / filename

        document = json.loads(
            source.read_text(encoding="utf-8")
        )

        sanitized = sanitize_document(
            document,
            sample_name,
        )

        payload = serialize_sample(sanitized)

        digest = hashlib.sha256(payload).hexdigest()

        checksum = (
            f"{digest}  {filename}\n"
        ).encode("ascii")

        prepared.append((
            filename,
            payload,
            checksum,
        ))

    output_directory.mkdir(
        parents=True,
        exist_ok=True,
    )

    for filename, _, _ in prepared:
        for name in (
            filename,
            f"{filename}.sha256",
        ):
            destination = output_directory / name

            if destination.exists() or destination.is_symlink():
                raise FileExistsError(
                    "Sample output already exists"
                )

    for filename, payload, checksum in prepared:
        destination = output_directory / filename

        checksum_path = (
            output_directory / f"{filename}.sha256"
        )

        with destination.open("xb") as file:
            file.write(payload)

        with checksum_path.open("xb") as file:
            file.write(checksum)

        print(f"Generated: {filename}")
        print(f"Generated: {filename}.sha256")

    return len(prepared)


def main():
    """Generate the four designated portfolio samples."""

    project_directory = Path(
        __file__
    ).resolve().parents[1]

    source_directory = (
        project_directory
        / "evidence"
        / "raw"
        / "verification"
    )

    output_directory = (
        project_directory
        / "evidence"
        / "samples"
    )

    try:
        count = generate_samples(
            source_directory,
            output_directory,
        )

    except Exception as error:
        print(
            "Sample generation failed: "
            f"{type(error).__name__}"
        )
        return 2

    print(f"\nSanitized samples generated: {count}")
    print("Original evidence was not modified.")
    print("Publication review remains required.")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
