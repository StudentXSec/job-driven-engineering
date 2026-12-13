
"""CloudTrail security control evaluations."""

from botocore.exceptions import BotoCoreError, ClientError

from src.aws_client import AWSClients
from src.config import Config
from src.models import ControlResult, Status


def check_cloudtrail_logging(
    aws: AWSClients, config: Config
) -> ControlResult:

    metadata = {
        "control_id": "LOG-01",
        "title": "CloudTrail actively logging",
        "service": "CloudTrail",
        "resource": config.cloudtrail_name,
    }

    try:
        client = aws.get("cloudtrail")

        response = client.describe_trails(
            trailNameList=[config.cloudtrail_name],
            includeShadowTrails=False,
        )

        trails = response["trailList"]

        if not trails:
            return ControlResult(
                **metadata,
                status=Status.FAIL,
                message="Required CloudTrail trail not found.",
                evidence={"trail_exists": False},
                remediation="Provision the required CloudTrail trail.",
            )

        trail = trails[0]

        status = client.get_trail_status(
            Name=trail["TrailARN"]
        )

        selectors = client.get_event_selectors(
            TrailName=trail["TrailARN"]
        )

        management_events = any(
            selector.get("IncludeManagementEvents") is True
            and selector.get("ReadWriteType") == "All"
            and not selector.get("ExcludeManagementEventSources")
            for selector in selectors.get("EventSelectors", [])
        )

        checks = {
            "IsLogging": status["IsLogging"],
            "IsMultiRegionTrail": trail["IsMultiRegionTrail"],
            "IncludeGlobalServiceEvents":
                trail["IncludeGlobalServiceEvents"],
            "LogFileValidationEnabled":
                trail["LogFileValidationEnabled"],
            "ManagementEventsEnabled": management_events,
            "ExpectedDestination":
                trail["S3BucketName"] == config.cloudtrail_bucket,
        }

        failed = [
            name for name, passed in checks.items()
            if passed is not True
        ]

        compliant = not failed

        return ControlResult(
            **metadata,
            status=Status.PASS if compliant else Status.FAIL,
            message=(
                "CloudTrail logging meets baseline"
                if compliant
                else "CloudTrail logging does not meet baseline"
            ),
            evidence={
                "trail_exists": True,
                "observed_configuration": checks,
                "failed_requirements": failed,
            },
            remediation=(
                "" if compliant
                else "Restore CloudTrail configuration to the approved baseline."
            ),
        )

    except ClientError as exc:
        return ControlResult(
            **metadata,
            status=Status.ERROR,
            message="Unable to retrieve CloudTrail configuration.",
            evidence={
                "error_code": exc.response["Error"]["Code"]
            },
        )

    except (BotoCoreError, KeyError) as exc:
        return ControlResult(
            **metadata,
            status=Status.ERROR,
            message="Unable to evaluate CloudTrail configuration.",
            evidence={"error_type": type(exc).__name__},
        )
