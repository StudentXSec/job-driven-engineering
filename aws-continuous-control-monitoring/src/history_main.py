"""Retrieve verified S3 evidence and generate historical reports."""

import argparse
import base64
import hashlib
import hmac
import json
import sys
from pathlib import Path

import boto3

from src.history import (
    RUN_ID_PATTERN,
    aggregate_history,
    write_history_reports,
)


def retrieve_verified_evidence(
    s3,
    bucket: str,
    account_id: str,
) -> list[dict]:
    """Retrieve and verify versioned assessment evidence."""

    documents = []
    paginator = s3.get_paginator("list_objects_v2")

    for page in paginator.paginate(
        Bucket=bucket,
        Prefix="runs/",
        ExpectedBucketOwner=account_id,
    ):
        for item in page.get("Contents", []):
            key = item["Key"]

            if not key.endswith(".json"):
                continue

            run_id = key.removeprefix("runs/").removesuffix(".json")

            if not RUN_ID_PATTERN.fullmatch(run_id):
                raise ValueError("Unexpected evidence object name")

            metadata = s3.head_object(
                Bucket=bucket,
                Key=key,
                ChecksumMode="ENABLED",
                ExpectedBucketOwner=account_id,
            )

            version = metadata.get("VersionId")

            if not version or version == "null":
                raise ValueError("Evidence object is not versioned")

            if metadata.get("ServerSideEncryption") != "AES256":
                raise ValueError("Unexpected evidence encryption")

            response = s3.get_object(
                Bucket=bucket,
                Key=key,
                VersionId=version,
                ChecksumMode="ENABLED",
                ExpectedBucketOwner=account_id,
            )

            stream = response["Body"]

            try:
                body = stream.read()
            finally:
                stream.close()

            if len(body) != metadata["ContentLength"]:
                raise ValueError("Evidence content length mismatch")

            digest = hashlib.sha256(body)

            expected_hex = metadata.get(
                "Metadata", {}
            ).get("sha256", "")

            expected_base64 = metadata.get(
                "ChecksumSHA256", ""
            )

            actual_base64 = base64.b64encode(
                digest.digest()
            ).decode("ascii")

            if not hmac.compare_digest(
                digest.hexdigest(), expected_hex
            ):
                raise ValueError("Evidence SHA-256 metadata mismatch")

            if not hmac.compare_digest(
                actual_base64, expected_base64
            ):
                raise ValueError("Evidence S3 checksum mismatch")

            document = json.loads(body)

            if document["run_id"] != run_id:
                raise ValueError("Evidence run identity mismatch")

            if document["scope"]["account_id"] != account_id:
                raise ValueError("Evidence account scope mismatch")

            documents.append(document)

    if not documents:
        raise ValueError("No assessment evidence found")

    return documents


def main() -> int:
    """Generate historical reports from verified evidence."""

    parser = argparse.ArgumentParser(
        description="Generate verified AWS assessment history."
    )

    parser.add_argument(
        "--bucket",
        required=True,
        help="S3 evidence bucket name",
    )

    parser.add_argument(
        "--profile",
        default="default",
        help="Authorized evidence-reading AWS profile",
    )

    parser.add_argument(
        "--region",
        default="us-east-1",
        help="AWS region",
    )

    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path("reports/local"),
        help="Historical report output directory",
    )

    args = parser.parse_args()

    try:
        session = boto3.Session(
            profile_name=args.profile,
            region_name=args.region,
        )

        identity = session.client(
            "sts"
        ).get_caller_identity()

        account_id = identity["Account"]

        if ":assumed-role/CCM-Monitor/" in identity["Arn"]:
            raise PermissionError(
                "Monitoring identity cannot generate history"
            )

        documents = retrieve_verified_evidence(
            session.client("s3"),
            args.bucket,
            account_id,
        )

        records = aggregate_history(documents)

        markdown_path, csv_path = write_history_reports(
            records,
            args.output_dir,
        )

        print("Historical evidence verification: PASS")
        print(f"Verified assessments: {len(records)}")
        print(f"Latest outcome: {records[-1].outcome}")
        print(f"Markdown report: {markdown_path}")
        print(f"CSV report: {csv_path}")

        return 0

    except Exception as exc:
        print(
            f"Historical reporting failed: {type(exc).__name__}",
            file=sys.stderr,
        )
        return 2


if __name__ == "__main__":
    sys.exit(main())
