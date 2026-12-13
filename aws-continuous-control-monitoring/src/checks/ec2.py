
"""EC2 and network security control evaluations."""

from botocore.exceptions import BotoCoreError, ClientError

from src.aws_client import AWSClients
from src.config import Config
from src.models import ControlResult, Status


def _error_result(metadata, exc):
    evidence = {"error_type": type(exc).__name__}

    if isinstance(exc, ClientError):
        evidence["error_code"] = exc.response["Error"]["Code"]

    return ControlResult(
        **metadata,
        status=Status.ERROR,
        message="Unable to reliably evaluate AWS configuration.",
        evidence=evidence,
    )


def _exposes_admin_port(rule: dict) -> bool:
    """Detect unrestricted inbound SSH or RDP access."""

    if rule["IsEgress"]:
        return False

    unrestricted = (
        rule.get("CidrIpv4") == "0.0.0.0/0"
        or rule.get("CidrIpv6") == "::/0"
    )

    if not unrestricted:
        return False

    protocol = str(rule["IpProtocol"])

    if protocol == "-1":
        return True

    if protocol not in ("tcp", "6"):
        return False

    start = rule["FromPort"]
    end = rule["ToPort"]

    return any(
        start <= port <= end
        for port in (22, 3389)
    )


def check_network_security(
    aws: AWSClients, config: Config
) -> ControlResult:

    metadata = {
        "control_id": "NET-01",
        "title": "No unrestricted inbound SSH or RDP",
        "service": "EC2",
        "resource": config.aws_region,
    }

    try:
        client = aws.get("ec2")

        paginator = client.get_paginator(
            "describe_security_group_rules"
        )

        violations = []
        evaluated_rules = 0

        for page in paginator.paginate():
            for rule in page["SecurityGroupRules"]:
                evaluated_rules += 1

                if _exposes_admin_port(rule):
                    violations.append({
                        "group_id": rule["GroupId"],
                        "rule_id": rule["SecurityGroupRuleId"],
                        "protocol": rule["IpProtocol"],
                        "from_port": rule.get("FromPort"),
                        "to_port": rule.get("ToPort"),
                        "cidr_ipv4": rule.get("CidrIpv4"),
                        "cidr_ipv6": rule.get("CidrIpv6"),
                    })

        compliant = not violations

        return ControlResult(
            **metadata,
            status=Status.PASS if compliant else Status.FAIL,
            message=(
                "No unrestricted administrative ingress detected"
                if compliant
                else "Unrestricted administrative ingress detected"
            ),
            evidence={
                "evaluated_rules": evaluated_rules,
                "violation_count": len(violations),
                "violations": violations,
            },
            remediation=(
                "" if compliant
                else "Remove unrestricted inbound SSH and RDP rules."
            ),
        )

    except (ClientError, BotoCoreError, KeyError) as exc:
        return _error_result(metadata, exc)


def check_ebs_encryption(
    aws: AWSClients, config: Config
) -> ControlResult:

    metadata = {
        "control_id": "EC2-01",
        "title": "EBS encryption enabled by default",
        "service": "EC2",
        "resource": config.aws_region,
    }

    try:
        response = aws.get("ec2").get_ebs_encryption_by_default()

        enabled = response["EbsEncryptionByDefault"] is True

        return ControlResult(
            **metadata,
            status=Status.PASS if enabled else Status.FAIL,
            message=(
                "EBS encryption enabled by default"
                if enabled
                else "EBS encryption disabled by default"
            ),
            evidence={
                "EbsEncryptionByDefault":
                    response["EbsEncryptionByDefault"]
            },
            remediation=(
                "" if enabled
                else "Enable EBS encryption by default in this region."
            ),
        )

    except (ClientError, BotoCoreError, KeyError) as exc:
        return _error_result(metadata, exc)
