
"""Entry point for continuous control monitoring."""

import argparse
import logging

from src.aws_client import AWSClients
from src.config import Config
from src.engine import run_controls, summarize_results
from src.evidence import (
    build_evidence,
    generate_run_id,
    utc_now,
    write_local_evidence,
    write_checksum,
    verify_evidence,
)
from src.reporting import (
    generate_markdown_report,
    write_markdown_report,
)
from src.storage import upload_evidence


logger = logging.getLogger(__name__)


def parse_args() -> argparse.Namespace:
    """Parse monitoring execution options."""

    parser = argparse.ArgumentParser(
        description="AWS Continuous Control Monitoring"
    )

    parser.add_argument(
        "--upload",
        action="store_true",
        help="Persist verified evidence in Amazon S3.",
    )

    return parser.parse_args()


def main() -> int:
    """Execute monitoring and persist the resulting evidence."""

    args = parse_args()

    logging.basicConfig(
        level=logging.INFO,
        format="%(levelname)s %(name)s: %(message)s",
    )

    run_id = generate_run_id()
    started_at = utc_now()

    try:
        config = Config.from_env()

        aws = AWSClients(config.aws_region)

        results = run_controls(aws, config)

        summary = summarize_results(results)

        document = build_evidence(
            config=config,
            results=results,
            run_id=run_id,
            started_at=started_at,
        )

        evidence_path = write_local_evidence(document)

        checksum_path = write_checksum(evidence_path)

        if not verify_evidence(evidence_path):
            raise RuntimeError(
                "Evidence integrity verification failed."
            )

    except Exception as exc:
        logger.error(
            "Monitoring execution failed: %s",
            type(exc).__name__,
        )

        return 2

    print("\nAWS Continuous Control Monitoring")
    print("=" * 60)

    print(f"Run ID: {run_id}")
    print(f"Started: {started_at}")
    print(f"Completed: {document['completed_at']}")

    print("\nControl Results")
    print("-" * 60)

    for result in results:
        print(
            f"{result.control_id} | "
            f"{result.status.value} | "
            f"{result.message}"
        )

    print("\nExecution Summary")
    print("-" * 60)

    for key, value in summary.items():
        print(f"{key}: {value}")

    print(f"\nEvidence saved: {evidence_path}")
    print(f"Checksum saved: {checksum_path}")
    print("Evidence integrity: VERIFIED")

    print("\nSecurity Reporting")
    print("-" * 60)

    reporting_failed = False

    try:
        report = generate_markdown_report(
            config=config,
            results=results,
            run_id=run_id,
            completed_at=document["completed_at"],
        )

        report_path = write_markdown_report(report)

        print(f"Report saved: {report_path}")
        print("Security report: GENERATED")

    except Exception as exc:
        logger.error(
            "Security reporting failed: %s",
            type(exc).__name__,
        )

        print("Security report: FAILED")
        print("Local evidence retained.")

        reporting_failed = True

    print("\nCloud Evidence Storage")
    print("-" * 60)

    if args.upload:
        try:
            receipt = upload_evidence(
                aws,
                config,
                evidence_path,
            )

            print("S3 upload: VERIFIED")
            print(f"Object key: {receipt['key']}")
            print(f"Version ID: {receipt['version_id']}")
            print("S3 checksum: VERIFIED")

        except Exception as exc:
            logger.error(
                "Cloud evidence persistence failed: %s",
                type(exc).__name__,
            )

            print("S3 upload: NOT CONFIRMED")
            print("Local evidence retained.")

            return 2

    else:
        print("S3 upload: SKIPPED (local mode)")

    if reporting_failed or summary["errors"]:
        return 2

    if summary["failed"]:
        return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
