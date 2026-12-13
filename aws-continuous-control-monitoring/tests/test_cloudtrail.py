
"""Unit tests for CloudTrail security controls."""

import pytest

from src.checks.cloudtrail import check_cloudtrail_logging
from src.models import Status


@pytest.mark.parametrize(
    "scenario, expected",
    [
        ("compliant", Status.PASS),
        ("logging_disabled", Status.FAIL),
        ("single_region", Status.FAIL),
        ("global_events_disabled", Status.FAIL),
        ("validation_disabled", Status.FAIL),
        ("management_events_disabled", Status.FAIL),
        ("read_only_events", Status.FAIL),
        ("excluded_event_sources", Status.FAIL),
        ("incorrect_destination", Status.FAIL),
    ],
)
def test_cloudtrail_configuration(
    aws_factory, config, scenario, expected
):
    aws, stubber = aws_factory("cloudtrail")

    trail_arn = (
        f"arn:aws:cloudtrail:{config.aws_region}:"
        f"{config.account_id}:trail/{config.cloudtrail_name}"
    )

    trail = {
        "Name": config.cloudtrail_name,
        "TrailARN": trail_arn,
        "S3BucketName": config.cloudtrail_bucket,
        "IsMultiRegionTrail": True,
        "IncludeGlobalServiceEvents": True,
        "LogFileValidationEnabled": True,
    }

    logging_status = {
        "IsLogging": True
    }

    selectors = {
        "EventSelectors": [
            {
                "ReadWriteType": "All",
                "IncludeManagementEvents": True,
                "ExcludeManagementEventSources": [],
            }
        ]
    }

    if scenario == "logging_disabled":
        logging_status["IsLogging"] = False

    elif scenario == "single_region":
        trail["IsMultiRegionTrail"] = False

    elif scenario == "global_events_disabled":
        trail["IncludeGlobalServiceEvents"] = False

    elif scenario == "validation_disabled":
        trail["LogFileValidationEnabled"] = False

    elif scenario == "management_events_disabled":
        selectors["EventSelectors"][0][
            "IncludeManagementEvents"
        ] = False

    elif scenario == "read_only_events":
        selectors["EventSelectors"][0][
            "ReadWriteType"
        ] = "ReadOnly"

    elif scenario == "excluded_event_sources":
        selectors["EventSelectors"][0][
            "ExcludeManagementEventSources"
        ] = ["kms.amazonaws.com"]

    elif scenario == "incorrect_destination":
        trail["S3BucketName"] = "unexpected-log-bucket"

    stubber.add_response(
        "describe_trails",
        {"trailList": [trail]},
        {
            "trailNameList": [config.cloudtrail_name],
            "includeShadowTrails": False,
        },
    )

    stubber.add_response(
        "get_trail_status",
        logging_status,
        {"Name": trail_arn},
    )

    stubber.add_response(
        "get_event_selectors",
        selectors,
        {"TrailName": trail_arn},
    )

    result = check_cloudtrail_logging(aws, config)

    assert result.control_id == "LOG-01"
    assert result.status == expected

    if expected == Status.FAIL:
        assert result.evidence["failed_requirements"]
    else:
        assert not result.evidence["failed_requirements"]


def test_missing_cloudtrail(
    aws_factory, config
):
    aws, stubber = aws_factory("cloudtrail")

    stubber.add_response(
        "describe_trails",
        {"trailList": []},
        {
            "trailNameList": [config.cloudtrail_name],
            "includeShadowTrails": False,
        },
    )

    result = check_cloudtrail_logging(aws, config)

    assert result.status == Status.FAIL
    assert result.evidence["trail_exists"] is False


def test_cloudtrail_access_denied(
    aws_factory, config
):
    aws, stubber = aws_factory("cloudtrail")

    stubber.add_client_error(
        "describe_trails",
        service_error_code="AccessDeniedException",
        http_status_code=403,
        expected_params={
            "trailNameList": [config.cloudtrail_name],
            "includeShadowTrails": False,
        },
    )

    result = check_cloudtrail_logging(aws, config)

    assert result.status == Status.ERROR
    assert (
        result.evidence["error_code"]
        == "AccessDeniedException"
    )
