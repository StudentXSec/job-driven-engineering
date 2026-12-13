
"""Unit tests for EC2 and network security controls."""

import pytest

from src.checks.ec2 import (
    check_network_security,
    check_ebs_encryption,
)

from src.models import Status


@pytest.mark.parametrize(
    "enabled, expected",
    [
        (True, Status.PASS),
        (False, Status.FAIL),
    ],
)
def test_ebs_encryption(
    aws_factory, config, enabled, expected
):
    aws, stubber = aws_factory("ec2")

    stubber.add_response(
        "get_ebs_encryption_by_default",
        {"EbsEncryptionByDefault": enabled},
        {},
    )

    result = check_ebs_encryption(aws, config)

    assert result.control_id == "EC2-01"
    assert result.status == expected
    assert (
        result.evidence["EbsEncryptionByDefault"]
        is enabled
    )


def test_ebs_access_denied(
    aws_factory, config
):
    aws, stubber = aws_factory("ec2")

    stubber.add_client_error(
        "get_ebs_encryption_by_default",
        service_error_code="UnauthorizedOperation",
        http_status_code=403,
        expected_params={},
    )

    result = check_ebs_encryption(aws, config)

    assert result.status == Status.ERROR


def security_group_rule(**overrides):
    """Create a synthetic security group rule."""

    rule = {
        "SecurityGroupRuleId": "sgr-0123456789abcdef0",
        "GroupId": "sg-0123456789abcdef0",
        "IsEgress": False,
        "IpProtocol": "tcp",
        "FromPort": 22,
        "ToPort": 22,
        "CidrIpv4": "0.0.0.0/0",
    }

    rule.update(overrides)

    return rule


@pytest.mark.parametrize(
    "overrides, expected",
    [
        ({}, Status.FAIL),

        (
            {"FromPort": 3389, "ToPort": 3389},
            Status.FAIL,
        ),

        (
            {"FromPort": 1, "ToPort": 100},
            Status.FAIL,
        ),

        (
            {"FromPort": 3000, "ToPort": 4000},
            Status.FAIL,
        ),

        (
            {"IpProtocol": "-1"},
            Status.FAIL,
        ),

        (
            {"IpProtocol": "6"},
            Status.FAIL,
        ),

        (
            {"CidrIpv4": "10.0.0.0/8"},
            Status.PASS,
        ),

        (
            {"FromPort": 443, "ToPort": 443},
            Status.PASS,
        ),

        (
            {"IsEgress": True},
            Status.PASS,
        ),

        (
            {"IpProtocol": "udp"},
            Status.PASS,
        ),
    ],
)
def test_network_security_rules(
    aws_factory, config, overrides, expected
):
    aws, stubber = aws_factory("ec2")

    rule = security_group_rule(**overrides)

    stubber.add_response(
        "describe_security_group_rules",
        {"SecurityGroupRules": [rule]},
        {},
    )

    result = check_network_security(aws, config)

    assert result.control_id == "NET-01"
    assert result.status == expected
    assert result.evidence["evaluated_rules"] == 1

    expected_violations = (
        1 if expected == Status.FAIL else 0
    )

    assert (
        result.evidence["violation_count"]
        == expected_violations
    )


@pytest.mark.parametrize(
    "cidr, expected",
    [
        ("::/0", Status.FAIL),
        ("2001:db8::/32", Status.PASS),
    ],
)
def test_ipv6_network_security(
    aws_factory, config, cidr, expected
):
    aws, stubber = aws_factory("ec2")

    rule = security_group_rule(CidrIpv6=cidr)
    rule.pop("CidrIpv4")

    stubber.add_response(
        "describe_security_group_rules",
        {"SecurityGroupRules": [rule]},
        {},
    )

    result = check_network_security(aws, config)

    assert result.status == expected


def test_network_security_pagination(
    aws_factory, config
):
    aws, stubber = aws_factory("ec2")

    safe_rule = security_group_rule(
        FromPort=443,
        ToPort=443,
    )

    unsafe_rule = security_group_rule(
        SecurityGroupRuleId="sgr-0123456789abcdef1"
    )

    stubber.add_response(
        "describe_security_group_rules",
        {
            "SecurityGroupRules": [safe_rule],
            "NextToken": "next-page",
        },
        {},
    )

    stubber.add_response(
        "describe_security_group_rules",
        {
            "SecurityGroupRules": [unsafe_rule]
        },
        {"NextToken": "next-page"},
    )

    result = check_network_security(aws, config)

    assert result.status == Status.FAIL
    assert result.evidence["evaluated_rules"] == 2
    assert result.evidence["violation_count"] == 1


def test_empty_security_group_rules(
    aws_factory, config
):
    aws, stubber = aws_factory("ec2")

    stubber.add_response(
        "describe_security_group_rules",
        {"SecurityGroupRules": []},
        {},
    )

    result = check_network_security(aws, config)

    assert result.status == Status.PASS
    assert result.evidence["evaluated_rules"] == 0
    assert result.evidence["violation_count"] == 0


def test_network_access_denied(
    aws_factory, config
):
    aws, stubber = aws_factory("ec2")

    stubber.add_client_error(
        "describe_security_group_rules",
        service_error_code="UnauthorizedOperation",
        http_status_code=403,
        expected_params={},
    )

    result = check_network_security(aws, config)

    assert result.status == Status.ERROR
