
"""Runtime configuration for AWS Continuous Control Monitoring."""

import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Config:
    aws_region: str
    account_id: str
    evidence_bucket: str
    test_bucket: str
    cloudtrail_bucket: str
    cloudtrail_name: str
    project_name: str = "aws-ccm"
    environment: str = "lab"
    schema_version: str = "1.0"

    @property
    def monitored_buckets(self) -> tuple[str, ...]:
        return (
            self.evidence_bucket,
            self.test_bucket,
            self.cloudtrail_bucket,
        )

    @classmethod
    def from_env(cls) -> "Config":
        required = (
            "AWS_ACCOUNT_ID",
            "CCM_EVIDENCE_BUCKET",
            "CCM_TEST_BUCKET",
            "CCM_CLOUDTRAIL_BUCKET",
            "CCM_CLOUDTRAIL_NAME",
        )

        missing = [
            name for name in required
            if not os.getenv(name)
        ]

        if missing:
            raise ValueError(
                "Missing configuration: " + ", ".join(missing)
            )

        return cls(
            aws_region=os.getenv("AWS_REGION", "us-east-1"),
            account_id=os.environ["AWS_ACCOUNT_ID"],
            evidence_bucket=os.environ["CCM_EVIDENCE_BUCKET"],
            test_bucket=os.environ["CCM_TEST_BUCKET"],
            cloudtrail_bucket=os.environ["CCM_CLOUDTRAIL_BUCKET"],
            cloudtrail_name=os.environ["CCM_CLOUDTRAIL_NAME"],
        )
