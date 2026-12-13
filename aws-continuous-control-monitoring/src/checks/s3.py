
"""S3 security control evaluations."""

import json

from botocore.exceptions import BotoCoreError, ClientError

from src.aws_client import AWSClients
from src.config import Config
from src.models import ControlResult, Status


def _error_result(metadata, exc):
    evidence = {"error_type": type(exc).__name__}

    if isinstance(exc, ClientError):
        evidence["error_code"] = exc.response["Error"]["Code"]

    return ControlResult(
        **metadata,
        status=Status.ERROR,
        message="Unable to reliably evaluate bucket configuration.",
        evidence=evidence,
    )


def check_public_access(
    aws: AWSClients, config: Config
) -> list[ControlResult]:

    results = []
    s3 = aws.get("s3")

    required_settings = (
        "BlockPublicAcls",
        "IgnorePublicAcls",
        "BlockPublicPolicy",
        "RestrictPublicBuckets",
    )

    for bucket in config.monitored_buckets:
        metadata = {
            "control_id": "S3-01",
            "title": "Block all public access",
            "service": "S3",
            "resource": bucket,
        }

        try:
            observed = s3.get_public_access_block(
                Bucket=bucket
            )["PublicAccessBlockConfiguration"]

            compliant = all(
                observed.get(setting) is True
                for setting in required_settings
            )

            results.append(ControlResult(
                **metadata,
                status=Status.PASS if compliant else Status.FAIL,
                message=(
                    "All public access blocks enabled"
                    if compliant
                    else "One or more public access blocks disabled"
                ),
                evidence=observed,
                remediation=(
                    "" if compliant
                    else "Enable all four bucket public access blocks."
                ),
            ))

        except ClientError as exc:
            if exc.response["Error"]["Code"] == (
                "NoSuchPublicAccessBlockConfiguration"
            ):
                results.append(ControlResult(
                    **metadata,
                    status=Status.FAIL,
                    message="Bucket public access block not configured.",
                    remediation="Configure all four public access blocks.",
                ))
            else:
                results.append(_error_result(metadata, exc))

        except (BotoCoreError, KeyError) as exc:
            results.append(_error_result(metadata, exc))

    return results


def check_encryption(
    aws: AWSClients, config: Config
) -> list[ControlResult]:

    results = []
    s3 = aws.get("s3")
    approved = {"AES256", "aws:kms", "aws:kms:dsse"}

    for bucket in config.monitored_buckets:
        metadata = {
            "control_id": "S3-02",
            "title": "Approved encryption at rest",
            "service": "S3",
            "resource": bucket,
        }

        try:
            response = s3.get_bucket_encryption(Bucket=bucket)

            rules = response[
                "ServerSideEncryptionConfiguration"
            ]["Rules"]

            algorithms = [
                rule["ApplyServerSideEncryptionByDefault"][
                    "SSEAlgorithm"
                ]
                for rule in rules
            ]

            compliant = bool(algorithms) and all(
                algorithm in approved
                for algorithm in algorithms
            )

            results.append(ControlResult(
                **metadata,
                status=Status.PASS if compliant else Status.FAIL,
                message=(
                    "Approved default encryption configured"
                    if compliant
                    else "Default encryption does not meet baseline"
                ),
                evidence={
                    "observed_algorithms": algorithms,
                    "approved_algorithms": sorted(approved),
                },
                remediation=(
                    "" if compliant
                    else "Configure approved server-side encryption."
                ),
            ))

        except ClientError as exc:
            if exc.response["Error"]["Code"] == (
                "ServerSideEncryptionConfigurationNotFoundError"
            ):
                results.append(ControlResult(
                    **metadata,
                    status=Status.FAIL,
                    message="Default encryption configuration not found.",
                    remediation="Configure approved default encryption.",
                ))
            else:
                results.append(_error_result(metadata, exc))

        except (BotoCoreError, KeyError) as exc:
            results.append(_error_result(metadata, exc))

    return results


def check_versioning(
    aws: AWSClients, config: Config
) -> list[ControlResult]:

    results = []
    s3 = aws.get("s3")

    for bucket in config.monitored_buckets:
        metadata = {
            "control_id": "S3-03",
            "title": "Bucket versioning enabled",
            "service": "S3",
            "resource": bucket,
        }

        try:
            response = s3.get_bucket_versioning(Bucket=bucket)
            observed = response.get("Status", "NotConfigured")
            compliant = observed == "Enabled"

            results.append(ControlResult(
                **metadata,
                status=Status.PASS if compliant else Status.FAIL,
                message=f"Bucket versioning: {observed}",
                evidence={"versioning_status": observed},
                remediation=(
                    "" if compliant
                    else "Enable bucket versioning."
                ),
            ))

        except (ClientError, BotoCoreError, KeyError) as exc:
            results.append(_error_result(metadata, exc))

    return results


def _as_list(value):
    return value if isinstance(value, list) else [value]


def _has_transport_deny(policy: dict, bucket: str) -> bool:
    """Recognize the explicit TLS deny required by our lab baseline."""

    bucket_arn = f"arn:aws:s3:::{bucket}"
    required_resources = {
        bucket_arn,
        f"{bucket_arn}/*",
    }

    for statement in _as_list(policy.get("Statement", [])):
        principal = statement.get("Principal")

        all_principals = (
            principal == "*"
            or principal == {"AWS": "*"}
            or principal == {"AWS": ["*"]}
        )

        actions = _as_list(statement.get("Action", []))
        resources = set(_as_list(statement.get("Resource", [])))

        condition = statement.get("Condition", {})
        secure_transport = condition.get(
            "Bool", {}
        ).get("aws:SecureTransport")

        explicit_false = secure_transport in (
            False, "false", ["false"], [False]
        )

        exact_condition = (
            set(condition) == {"Bool"}
            and set(condition["Bool"]) == {"aws:SecureTransport"}
        ) if explicit_false else False

        if (
            statement.get("Effect") == "Deny"
            and all_principals
            and ("s3:*" in actions or "*" in actions)
            and required_resources.issubset(resources)
            and explicit_false
            and exact_condition
            and not any(
                key in statement
                for key in ("NotPrincipal", "NotAction", "NotResource")
            )
        ):
            return True

    return False


def check_secure_transport(
    aws: AWSClients, config: Config
) -> list[ControlResult]:

    results = []
    s3 = aws.get("s3")

    for bucket in config.monitored_buckets:
        metadata = {
            "control_id": "S3-04",
            "title": "Insecure HTTP transport denied",
            "service": "S3",
            "resource": bucket,
        }

        try:
            response = s3.get_bucket_policy(Bucket=bucket)
            policy = json.loads(response["Policy"])

            compliant = _has_transport_deny(policy, bucket)

            results.append(ControlResult(
                **metadata,
                status=Status.PASS if compliant else Status.FAIL,
                message=(
                    "Required insecure transport deny present"
                    if compliant
                    else "Required insecure transport deny not found"
                ),
                evidence={
                    "required_transport_deny_present": compliant
                },
                remediation=(
                    "" if compliant
                    else "Add an explicit deny for insecure transport."
                ),
            ))

        except ClientError as exc:
            if exc.response["Error"]["Code"] == "NoSuchBucketPolicy":
                results.append(ControlResult(
                    **metadata,
                    status=Status.FAIL,
                    message="Bucket policy not configured.",
                    remediation="Configure a secure transport bucket policy.",
                ))
            else:
                results.append(_error_result(metadata, exc))

        except (
            BotoCoreError,
            KeyError,
            ValueError,
            TypeError,
        ) as exc:
            results.append(_error_result(metadata, exc))

    return results
