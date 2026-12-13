
"""Orchestration engine for continuous security control monitoring."""

import logging
from collections import Counter
from dataclasses import dataclass
from typing import Callable

from src.aws_client import AWSClients
from src.config import Config
from src.models import ControlResult, Status

from src.checks.iam import (
    check_root_mfa,
    check_root_access_keys,
    check_password_policy,
)

from src.checks.s3 import (
    check_public_access,
    check_encryption,
    check_versioning,
    check_secure_transport,
)

from src.checks.cloudtrail import check_cloudtrail_logging

from src.checks.ec2 import (
    check_network_security,
    check_ebs_encryption,
)


logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class ControlDefinition:
    control_id: str
    title: str
    service: str
    check: Callable
    bucket_scoped: bool = False


CONTROLS = (
    ControlDefinition(
        "IAM-01", "Root account MFA enabled",
        "IAM", check_root_mfa,
    ),
    ControlDefinition(
        "IAM-02", "No root account access keys",
        "IAM", check_root_access_keys,
    ),
    ControlDefinition(
        "IAM-03", "IAM password policy meets baseline",
        "IAM", check_password_policy,
    ),
    ControlDefinition(
        "LOG-01", "CloudTrail actively logging",
        "CloudTrail", check_cloudtrail_logging,
    ),
    ControlDefinition(
        "S3-01", "Block all public access",
        "S3", check_public_access, True,
    ),
    ControlDefinition(
        "S3-02", "Approved encryption at rest",
        "S3", check_encryption, True,
    ),
    ControlDefinition(
        "S3-03", "Bucket versioning enabled",
        "S3", check_versioning, True,
    ),
    ControlDefinition(
        "S3-04", "Insecure HTTP transport denied",
        "S3", check_secure_transport, True,
    ),
    ControlDefinition(
        "NET-01", "No unrestricted inbound SSH or RDP",
        "EC2", check_network_security,
    ),
    ControlDefinition(
        "EC2-01", "EBS encryption enabled by default",
        "EC2", check_ebs_encryption,
    ),
)


def _expected_resources(
    control: ControlDefinition,
    config: Config,
) -> tuple[str, ...]:

    if control.bucket_scoped:
        return config.monitored_buckets

    if control.service == "IAM":
        return (config.account_id,)

    if control.service == "CloudTrail":
        return (config.cloudtrail_name,)

    return (config.aws_region,)


def run_controls(
    aws: AWSClients,
    config: Config,
) -> list[ControlResult]:

    identity = aws.identity()

    if identity["Account"] != config.account_id:
        raise RuntimeError(
            "Authenticated AWS account does not match "
            "the configured monitoring account."
        )

    results = []

    for control in CONTROLS:
        resources = _expected_resources(control, config)

        try:
            output = control.check(aws, config)

            evaluations = (
                output if isinstance(output, list)
                else [output]
            )

            if not all(
                isinstance(result, ControlResult)
                and result.control_id == control.control_id
                for result in evaluations
            ):
                raise ValueError("Invalid control result.")

            observed = Counter(
                result.resource for result in evaluations
            )

            if observed != Counter(resources):
                raise ValueError(
                    "Incomplete or duplicate resource evaluations."
                )

            results.extend(evaluations)

        except Exception as exc:
            logger.error(
                "Control %s encountered %s",
                control.control_id,
                type(exc).__name__,
            )

            for resource in resources:
                results.append(
                    ControlResult(
                        control_id=control.control_id,
                        title=control.title,
                        service=control.service,
                        resource=resource,
                        status=Status.ERROR,
                        message="Unexpected control execution error.",
                        evidence={
                            "error_type": type(exc).__name__
                        },
                    )
                )

    return results


def summarize_results(
    results: list[ControlResult],
) -> dict:

    counts = Counter(
        result.status.value for result in results
    )

    applicable = (
        counts["PASS"]
        + counts["FAIL"]
        + counts["ERROR"]
    )

    return {
        "total_controls": len({
            result.control_id for result in results
        }),
        "total_evaluations": len(results),
        "passed": counts["PASS"],
        "failed": counts["FAIL"],
        "errors": counts["ERROR"],
        "not_applicable": counts["N/A"],
        "pass_rate": (
            round(counts["PASS"] / applicable * 100, 2)
            if applicable else None
        ),
    }
