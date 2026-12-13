
"""IAM security control evaluations."""

from botocore.exceptions import BotoCoreError, ClientError

from src.aws_client import AWSClients
from src.config import Config
from src.models import ControlResult, Status


def check_root_mfa(
    aws: AWSClients, config: Config
) -> ControlResult:
    metadata = {
        "control_id": "IAM-01",
        "title": "Root account MFA enabled",
        "service": "IAM",
        "resource": config.account_id,
    }

    try:
        summary = aws.get("iam").get_account_summary()["SummaryMap"]
        enabled = summary["AccountMFAEnabled"] == 1

        return ControlResult(
            **metadata,
            status=Status.PASS if enabled else Status.FAIL,
            message="Root MFA enabled" if enabled else "Root MFA disabled",
            evidence={
                "AccountMFAEnabled": summary["AccountMFAEnabled"]
            },
            remediation="" if enabled else "Enable MFA on the root account.",
        )

    except (ClientError, BotoCoreError, KeyError) as exc:
        return ControlResult(
            **metadata,
            status=Status.ERROR,
            message="Unable to evaluate root MFA.",
            evidence={"error_type": type(exc).__name__},
        )


def check_root_access_keys(
    aws: AWSClients, config: Config
) -> ControlResult:
    metadata = {
        "control_id": "IAM-02",
        "title": "No root account access keys",
        "service": "IAM",
        "resource": config.account_id,
    }

    try:
        summary = aws.get("iam").get_account_summary()["SummaryMap"]
        key_count = summary["AccountAccessKeysPresent"]
        compliant = key_count == 0

        return ControlResult(
            **metadata,
            status=Status.PASS if compliant else Status.FAIL,
            message=(
                "No root access keys present"
                if compliant
                else "Root access keys detected"
            ),
            evidence={"AccountAccessKeysPresent": key_count},
            remediation=(
                "" if compliant
                else "Investigate dependencies and remove root access keys."
            ),
        )

    except (ClientError, BotoCoreError, KeyError) as exc:
        return ControlResult(
            **metadata,
            status=Status.ERROR,
            message="Unable to evaluate root access keys.",
            evidence={"error_type": type(exc).__name__},
        )


def check_password_policy(
    aws: AWSClients, config: Config
) -> ControlResult:
    metadata = {
        "control_id": "IAM-03",
        "title": "IAM password policy meets baseline",
        "service": "IAM",
        "resource": config.account_id,
    }

    baseline = {
        "MinimumPasswordLength": 14,
        "RequireUppercaseCharacters": True,
        "RequireLowercaseCharacters": True,
        "RequireNumbers": True,
        "RequireSymbols": True,
        "PasswordReusePrevention": 24,
    }

    try:
        policy = aws.get("iam").get_account_password_policy()[
            "PasswordPolicy"
        ]

        checks = {
            "MinimumPasswordLength":
                policy.get("MinimumPasswordLength", 0) >= 14,
            "RequireUppercaseCharacters":
                policy.get("RequireUppercaseCharacters", False),
            "RequireLowercaseCharacters":
                policy.get("RequireLowercaseCharacters", False),
            "RequireNumbers":
                policy.get("RequireNumbers", False),
            "RequireSymbols":
                policy.get("RequireSymbols", False),
            "PasswordReusePrevention":
                policy.get("PasswordReusePrevention", 0) >= 24,
        }

        failed_requirements = [
            name for name, passed in checks.items() if not passed
        ]

        compliant = not failed_requirements

        return ControlResult(
            **metadata,
            status=Status.PASS if compliant else Status.FAIL,
            message=(
                "Password policy meets baseline"
                if compliant
                else "Password policy does not meet baseline"
            ),
            evidence={
                "baseline": baseline,
                "observed_policy": policy,
                "failed_requirements": failed_requirements,
            },
            remediation=(
                "" if compliant
                else "Update the IAM password policy to meet the baseline."
            ),
        )

    except ClientError as exc:
        error_code = exc.response["Error"]["Code"]

        if error_code == "NoSuchEntity":
            return ControlResult(
                **metadata,
                status=Status.FAIL,
                message="No custom IAM password policy configured.",
                evidence={
                    "custom_policy_exists": False,
                    "baseline": baseline,
                },
                remediation="Configure an approved IAM password policy.",
            )

        return ControlResult(
            **metadata,
            status=Status.ERROR,
            message="Unable to retrieve IAM password policy.",
            evidence={"error_code": error_code},
        )

    except (BotoCoreError, KeyError) as exc:
        return ControlResult(
            **metadata,
            status=Status.ERROR,
            message="Unable to evaluate IAM password policy.",
            evidence={"error_type": type(exc).__name__},
        )
