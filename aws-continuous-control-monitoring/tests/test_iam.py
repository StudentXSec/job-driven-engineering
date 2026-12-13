
"""Unit tests for IAM security controls."""

import pytest

from src.checks.iam import (
    check_root_mfa,
    check_root_access_keys,
    check_password_policy,
)

from src.models import Status


@pytest.mark.parametrize(
    "enabled, expected",
    [
        (1, Status.PASS),
        (0, Status.FAIL),
    ],
)
def test_root_mfa(
    aws_factory, config, enabled, expected
):
    aws, stubber = aws_factory("iam")

    stubber.add_response(
        "get_account_summary",
        {
            "SummaryMap": {
                "AccountMFAEnabled": enabled
            }
        },
        {},
    )

    result = check_root_mfa(aws, config)

    assert result.control_id == "IAM-01"
    assert result.status == expected
    assert result.evidence["AccountMFAEnabled"] == enabled


@pytest.mark.parametrize(
    "key_count, expected",
    [
        (0, Status.PASS),
        (1, Status.FAIL),
    ],
)
def test_root_access_keys(
    aws_factory, config, key_count, expected
):
    aws, stubber = aws_factory("iam")

    stubber.add_response(
        "get_account_summary",
        {
            "SummaryMap": {
                "AccountAccessKeysPresent": key_count
            }
        },
        {},
    )

    result = check_root_access_keys(aws, config)

    assert result.control_id == "IAM-02"
    assert result.status == expected
    assert (
        result.evidence["AccountAccessKeysPresent"]
        == key_count
    )


@pytest.mark.parametrize(
    "check",
    [
        check_root_mfa,
        check_root_access_keys,
    ],
)
def test_account_summary_access_denied(
    aws_factory, config, check
):
    aws, stubber = aws_factory("iam")

    stubber.add_client_error(
        "get_account_summary",
        service_error_code="AccessDenied",
        service_message="Access denied",
        http_status_code=403,
        expected_params={},
    )

    result = check(aws, config)

    assert result.status == Status.ERROR


def test_missing_mfa_evidence(
    aws_factory, config
):
    aws, stubber = aws_factory("iam")

    stubber.add_response(
        "get_account_summary",
        {"SummaryMap": {}},
        {},
    )

    result = check_root_mfa(aws, config)

    assert result.status == Status.ERROR


@pytest.mark.parametrize(
    "minimum_length, expected",
    [
        (14, Status.PASS),
        (8, Status.FAIL),
    ],
)
def test_password_policy(
    aws_factory, config, minimum_length, expected
):
    aws, stubber = aws_factory("iam")

    stubber.add_response(
        "get_account_password_policy",
        {
            "PasswordPolicy": {
                "MinimumPasswordLength": minimum_length,
                "RequireUppercaseCharacters": True,
                "RequireLowercaseCharacters": True,
                "RequireNumbers": True,
                "RequireSymbols": True,
                "PasswordReusePrevention": 24,
            }
        },
        {},
    )

    result = check_password_policy(aws, config)

    assert result.control_id == "IAM-03"
    assert result.status == expected


@pytest.mark.parametrize(
    "error_code, http_status, expected",
    [
        ("NoSuchEntity", 404, Status.FAIL),
        ("AccessDenied", 403, Status.ERROR),
    ],
)
def test_password_policy_api_errors(
    aws_factory, config,
    error_code, http_status, expected
):
    aws, stubber = aws_factory("iam")

    stubber.add_client_error(
        "get_account_password_policy",
        service_error_code=error_code,
        http_status_code=http_status,
        expected_params={},
    )

    result = check_password_policy(aws, config)

    assert result.status == expected
