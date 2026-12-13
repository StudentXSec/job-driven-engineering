
"""Shared fixtures for isolated AWS control testing."""

from unittest.mock import Mock

import boto3
import pytest

from botocore.stub import Stubber

from src.aws_client import AWSClients
from src.config import Config


@pytest.fixture
def config():
    return Config(
        aws_region="us-east-1",
        account_id="123456789012",
        evidence_bucket="ccm-test-evidence",
        test_bucket="ccm-test-resource",
        cloudtrail_bucket="ccm-test-cloudtrail",
        cloudtrail_name="ccm-test-trail",
    )


@pytest.fixture
def aws_factory():
    active_stubbers = []

    def factory(service):
        client = boto3.client(
            service,
            region_name="us-east-1",
            aws_access_key_id="testing",
            aws_secret_access_key="testing",
            aws_session_token="testing",
        )

        stubber = Stubber(client)
        stubber.activate()
        active_stubbers.append(stubber)

        aws = Mock(spec=AWSClients)

        def get_client(requested_service):
            if requested_service != service:
                raise ValueError(
                    "Unexpected AWS service requested."
                )

            return client

        aws.get.side_effect = get_client

        aws.identity.return_value = {
            "Account": "123456789012"
        }

        return aws, stubber

    yield factory

    for stubber in active_stubbers:
        try:
            stubber.assert_no_pending_responses()
        finally:
            stubber.deactivate()
