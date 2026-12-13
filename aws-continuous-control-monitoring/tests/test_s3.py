
"""Unit tests for S3 security controls."""

import json

import pytest

from src.checks.s3 import (
    check_public_access,
    check_encryption,
    check_versioning,
    check_secure_transport,
)

from src.models import Status


def assert_results(results, config, control_id, expected):
    """Verify status and complete resource coverage."""

    assert len(results) == 3

    assert {result.resource for result in results} == set(
        config.monitored_buckets
    )

    assert all(
        result.control_id == control_id
        for result in results
    )

    assert all(
        result.status == expected
        for result in results
    )


# S3-01: Public access protection

@pytest.mark.parametrize(
    "block_public_policy, expected",
    [
        (True, Status.PASS),
        (False, Status.FAIL),
    ],
)
def test_public_access(
    aws_factory, config, block_public_policy, expected
):
    aws, stubber = aws_factory("s3")

    for bucket in config.monitored_buckets:
        stubber.add_response(
            "get_public_access_block",
            {
                "PublicAccessBlockConfiguration": {
                    "BlockPublicAcls": True,
                    "IgnorePublicAcls": True,
                    "BlockPublicPolicy": block_public_policy,
                    "RestrictPublicBuckets": True,
                }
            },
            {"Bucket": bucket},
        )

    results = check_public_access(aws, config)

    assert_results(results, config, "S3-01", expected)


# S3-02: Default encryption

@pytest.mark.parametrize(
    "algorithm, expected",
    [
        ("AES256", Status.PASS),
        ("aws:kms", Status.PASS),
        ("aws:kms:dsse", Status.PASS),
        ("unsupported", Status.FAIL),
    ],
)
def test_encryption(
    aws_factory, config, algorithm, expected
):
    aws, stubber = aws_factory("s3")

    for bucket in config.monitored_buckets:
        stubber.add_response(
            "get_bucket_encryption",
            {
                "ServerSideEncryptionConfiguration": {
                    "Rules": [
                        {
                            "ApplyServerSideEncryptionByDefault": {
                                "SSEAlgorithm": algorithm
                            }
                        }
                    ]
                }
            },
            {"Bucket": bucket},
        )

    results = check_encryption(aws, config)

    assert_results(results, config, "S3-02", expected)


# S3-03: Bucket versioning

@pytest.mark.parametrize(
    "response, expected",
    [
        ({"Status": "Enabled"}, Status.PASS),
        ({"Status": "Suspended"}, Status.FAIL),
        ({}, Status.FAIL),
    ],
)
def test_versioning(
    aws_factory, config, response, expected
):
    aws, stubber = aws_factory("s3")

    for bucket in config.monitored_buckets:
        stubber.add_response(
            "get_bucket_versioning",
            response,
            {"Bucket": bucket},
        )

    results = check_versioning(aws, config)

    assert_results(results, config, "S3-03", expected)


# S3-04: Secure transport

def transport_policy(bucket):
    """Create a compliant baseline bucket policy."""

    arn = f"arn:aws:s3:::{bucket}"

    return {
        "Version": "2012-10-17",
        "Statement": [
            {
                "Sid": "DenyInsecureTransport",
                "Effect": "Deny",
                "Principal": "*",
                "Action": "s3:*",
                "Resource": [
                    arn,
                    f"{arn}/*",
                ],
                "Condition": {
                    "Bool": {
                        "aws:SecureTransport": "false"
                    }
                },
            }
        ],
    }


@pytest.mark.parametrize(
    "scenario, expected",
    [
        ("compliant", Status.PASS),
        ("allow_instead_of_deny", Status.FAIL),
        ("restricted_principal", Status.FAIL),
        ("incomplete_resources", Status.FAIL),
        ("additional_condition", Status.FAIL),
        ("missing_statement", Status.FAIL),
    ],
)
def test_secure_transport(
    aws_factory, config, scenario, expected
):
    aws, stubber = aws_factory("s3")

    for bucket in config.monitored_buckets:
        policy = transport_policy(bucket)
        statement = policy["Statement"][0]

        if scenario == "allow_instead_of_deny":
            statement["Effect"] = "Allow"

        elif scenario == "restricted_principal":
            statement["Principal"] = {
                "AWS": "arn:aws:iam::123456789012:root"
            }

        elif scenario == "incomplete_resources":
            statement["Resource"] = [
                f"arn:aws:s3:::{bucket}/*"
            ]

        elif scenario == "additional_condition":
            statement["Condition"]["Bool"][
                "aws:MultiFactorAuthPresent"
            ] = "true"

        elif scenario == "missing_statement":
            policy["Statement"] = []

        stubber.add_response(
            "get_bucket_policy",
            {"Policy": json.dumps(policy)},
            {"Bucket": bucket},
        )

    results = check_secure_transport(aws, config)

    assert_results(results, config, "S3-04", expected)


# Missing security configurations

@pytest.mark.parametrize(
    "check, operation, control_id, error_code",
    [
        (
            check_public_access,
            "get_public_access_block",
            "S3-01",
            "NoSuchPublicAccessBlockConfiguration",
        ),
        (
            check_encryption,
            "get_bucket_encryption",
            "S3-02",
            "ServerSideEncryptionConfigurationNotFoundError",
        ),
        (
            check_secure_transport,
            "get_bucket_policy",
            "S3-04",
            "NoSuchBucketPolicy",
        ),
    ],
)
def test_missing_configuration(
    aws_factory, config,
    check, operation, control_id, error_code
):
    aws, stubber = aws_factory("s3")

    for bucket in config.monitored_buckets:
        stubber.add_client_error(
            operation,
            service_error_code=error_code,
            http_status_code=404,
            expected_params={"Bucket": bucket},
        )

    results = check(aws, config)

    assert_results(results, config, control_id, Status.FAIL)


# Permission failures

@pytest.mark.parametrize(
    "check, operation, control_id",
    [
        (
            check_public_access,
            "get_public_access_block",
            "S3-01",
        ),
        (
            check_encryption,
            "get_bucket_encryption",
            "S3-02",
        ),
        (
            check_versioning,
            "get_bucket_versioning",
            "S3-03",
        ),
        (
            check_secure_transport,
            "get_bucket_policy",
            "S3-04",
        ),
    ],
)
def test_access_denied(
    aws_factory, config, check, operation, control_id
):
    aws, stubber = aws_factory("s3")

    for bucket in config.monitored_buckets:
        stubber.add_client_error(
            operation,
            service_error_code="AccessDenied",
            http_status_code=403,
            expected_params={"Bucket": bucket},
        )

    results = check(aws, config)

    assert_results(results, config, control_id, Status.ERROR)


# Resource-level failure isolation

def test_mixed_bucket_versioning_results(
    aws_factory, config
):
    aws, stubber = aws_factory("s3")

    stubber.add_response(
        "get_bucket_versioning",
        {"Status": "Enabled"},
        {"Bucket": config.evidence_bucket},
    )

    stubber.add_response(
        "get_bucket_versioning",
        {"Status": "Suspended"},
        {"Bucket": config.test_bucket},
    )

    stubber.add_client_error(
        "get_bucket_versioning",
        service_error_code="AccessDenied",
        http_status_code=403,
        expected_params={
            "Bucket": config.cloudtrail_bucket
        },
    )

    results = check_versioning(aws, config)

    assert len(results) == 3

    observed = {
        result.resource: result.status
        for result in results
    }

    assert observed == {
        config.evidence_bucket: Status.PASS,
        config.test_bucket: Status.FAIL,
        config.cloudtrail_bucket: Status.ERROR,
    }
