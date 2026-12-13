
"""Unit tests for control orchestration and reporting metrics."""

from unittest.mock import Mock

import pytest

import src.engine as engine

from src.aws_client import AWSClients
from src.engine import (
    ControlDefinition,
    run_controls,
    summarize_results,
)
from src.models import ControlResult, Status


@pytest.fixture
def mock_aws(config):
    """Create an AWS client without making network calls."""

    aws = Mock(spec=AWSClients)

    aws.identity.return_value = {
        "Account": config.account_id
    }

    return aws


def make_result(
    resource,
    status=Status.PASS,
    control_id="TEST-01",
    service="IAM",
):
    """Create a synthetic control evaluation."""

    return ControlResult(
        control_id=control_id,
        title="Synthetic control",
        service=service,
        resource=resource,
        status=status,
        message="Synthetic test result.",
        evidence={},
    )


def install_control(
    monkeypatch,
    check,
    bucket_scoped=False,
):
    """Replace the production registry for isolated testing."""

    definition = ControlDefinition(
        control_id="TEST-01",
        title="Synthetic control",
        service="S3" if bucket_scoped else "IAM",
        check=check,
        bucket_scoped=bucket_scoped,
    )

    monkeypatch.setattr(
        engine,
        "CONTROLS",
        (definition,),
    )


def test_control_registry():
    """Verify that all ten expected controls are registered."""

    expected = {
        "IAM-01",
        "IAM-02",
        "IAM-03",
        "LOG-01",
        "S3-01",
        "S3-02",
        "S3-03",
        "S3-04",
        "NET-01",
        "EC2-01",
    }

    observed = {
        control.control_id
        for control in engine.CONTROLS
    }

    assert len(engine.CONTROLS) == 10
    assert observed == expected

    assert sum(
        control.bucket_scoped
        for control in engine.CONTROLS
    ) == 4


def test_account_mismatch(
    monkeypatch, mock_aws, config
):
    """Prevent execution against an unintended account."""

    check = Mock()

    install_control(monkeypatch, check)

    mock_aws.identity.return_value = {
        "Account": "999999999999"
    }

    with pytest.raises(RuntimeError):
        run_controls(mock_aws, config)

    check.assert_not_called()


def test_successful_control(
    monkeypatch, mock_aws, config
):
    check = Mock(
        return_value=make_result(config.account_id)
    )

    install_control(monkeypatch, check)

    results = run_controls(mock_aws, config)

    assert len(results) == 1
    assert results[0].status == Status.PASS

    check.assert_called_once_with(mock_aws, config)


def test_control_exception(
    monkeypatch, mock_aws, config
):
    """Unexpected exceptions must produce ERROR results."""

    check = Mock(
        side_effect=RuntimeError("Synthetic failure")
    )

    install_control(monkeypatch, check)

    results = run_controls(mock_aws, config)

    assert len(results) == 1
    assert results[0].status == Status.ERROR
    assert results[0].resource == config.account_id


def test_failure_isolation(
    monkeypatch, mock_aws, config
):
    """One crashing control must not stop other controls."""

    broken = Mock(
        side_effect=RuntimeError("Synthetic failure")
    )

    healthy = Mock(
        return_value=make_result(
            config.account_id,
            control_id="TEST-02",
        )
    )

    definitions = (
        ControlDefinition(
            control_id="TEST-01",
            title="Broken control",
            service="IAM",
            check=broken,
        ),
        ControlDefinition(
            control_id="TEST-02",
            title="Healthy control",
            service="IAM",
            check=healthy,
        ),
    )

    monkeypatch.setattr(
        engine,
        "CONTROLS",
        definitions,
    )

    results = run_controls(mock_aws, config)

    assert len(results) == 2

    assert results[0].status == Status.ERROR
    assert results[1].status == Status.PASS

    healthy.assert_called_once_with(mock_aws, config)


def test_complete_bucket_coverage(
    monkeypatch, mock_aws, config
):
    check = Mock(
        return_value=[
            make_result(bucket, service="S3")
            for bucket in config.monitored_buckets
        ]
    )

    install_control(
        monkeypatch,
        check,
        bucket_scoped=True,
    )

    results = run_controls(mock_aws, config)

    assert len(results) == 3

    assert {
        result.resource for result in results
    } == set(config.monitored_buckets)

    assert all(
        result.status == Status.PASS
        for result in results
    )


@pytest.mark.parametrize(
    "scenario",
    [
        "missing_resource",
        "duplicate_resource",
        "unexpected_resource",
        "incorrect_control_id",
        "invalid_result_type",
        "empty_results",
    ],
)
def test_invalid_control_results(
    monkeypatch, mock_aws, config, scenario
):
    """Incomplete or malformed results must fail safely."""

    returned = [
        make_result(bucket, service="S3")
        for bucket in config.monitored_buckets
    ]

    if scenario == "missing_resource":
        returned.pop()

    elif scenario == "duplicate_resource":
        returned[2] = returned[0]

    elif scenario == "unexpected_resource":
        returned[2] = make_result(
            "unexpected-bucket",
            service="S3",
        )

    elif scenario == "incorrect_control_id":
        returned[0] = make_result(
            config.evidence_bucket,
            control_id="WRONG-01",
            service="S3",
        )

    elif scenario == "invalid_result_type":
        returned[0] = {"status": "PASS"}

    elif scenario == "empty_results":
        returned = []

    check = Mock(return_value=returned)

    install_control(
        monkeypatch,
        check,
        bucket_scoped=True,
    )

    results = run_controls(mock_aws, config)

    assert len(results) == 3

    assert {
        result.resource for result in results
    } == set(config.monitored_buckets)

    assert all(
        result.status == Status.ERROR
        for result in results
    )


def test_summary_mixed_results():
    """Errors must not inflate the reported pass rate."""

    results = [
        make_result("resource-a", Status.PASS),
        make_result("resource-b", Status.PASS),
        make_result("resource-c", Status.FAIL),
        make_result(
            "resource-d",
            Status.ERROR,
            control_id="TEST-02",
        ),
        make_result(
            "resource-e",
            Status.NA,
            control_id="TEST-03",
        ),
    ]

    summary = summarize_results(results)

    assert summary["total_controls"] == 3
    assert summary["total_evaluations"] == 5
    assert summary["passed"] == 2
    assert summary["failed"] == 1
    assert summary["errors"] == 1
    assert summary["not_applicable"] == 1
    assert summary["pass_rate"] == 50.0


def test_summary_all_pass():
    results = [
        make_result("resource-a", Status.PASS),
        make_result("resource-b", Status.PASS),
    ]

    summary = summarize_results(results)

    assert summary["pass_rate"] == 100.0


def test_summary_all_errors():
    results = [
        make_result("resource-a", Status.ERROR),
        make_result("resource-b", Status.ERROR),
    ]

    summary = summarize_results(results)

    assert summary["pass_rate"] == 0.0
    assert summary["errors"] == 2
    assert summary["passed"] == 0


def test_summary_all_not_applicable():
    results = [
        make_result("resource-a", Status.NA),
    ]

    summary = summarize_results(results)

    assert summary["pass_rate"] is None
    assert summary["not_applicable"] == 1


def test_summary_empty_results():
    summary = summarize_results([])

    assert summary["total_controls"] == 0
    assert summary["total_evaluations"] == 0
    assert summary["pass_rate"] is None
