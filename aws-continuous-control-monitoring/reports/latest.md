# AWS Continuous Control Monitoring

**Run ID:** `20261213T215432Z-bec29cad11e94aeba3a7bf6709654b0c`
**Completed (UTC):** 2026-12-13T21:54:35.511951+00:00

## Executive Summary

| Metric | Value |
|---|---:|
| Security controls | 10 |
| Resource evaluations | 18 |
| Passed | 16 |
| Failed | 2 |
| Errors | 0 |
| Not applicable | 0 |
| Pass rate | 88.89% |

## Control Assessment

| Control | Description | Resource | Status |
|---|---|---|---|
| IAM-01 | Root MFA | AWS account | PASS |
| IAM-02 | Root access keys | AWS account | PASS |
| IAM-03 | IAM password policy | AWS account | FAIL |
| LOG-01 | CloudTrail logging | Monitoring trail | PASS |
| S3-01 | S3 public access protection | Evidence bucket | PASS |
| S3-01 | S3 public access protection | Test bucket | PASS |
| S3-01 | S3 public access protection | CloudTrail bucket | PASS |
| S3-02 | S3 default encryption | Evidence bucket | PASS |
| S3-02 | S3 default encryption | Test bucket | PASS |
| S3-02 | S3 default encryption | CloudTrail bucket | PASS |
| S3-03 | S3 bucket versioning | Evidence bucket | PASS |
| S3-03 | S3 bucket versioning | Test bucket | PASS |
| S3-03 | S3 bucket versioning | CloudTrail bucket | PASS |
| S3-04 | S3 secure transport | Evidence bucket | PASS |
| S3-04 | S3 secure transport | Test bucket | PASS |
| S3-04 | S3 secure transport | CloudTrail bucket | PASS |
| NET-01 | Administrative network ingress | Monitored region | PASS |
| EC2-01 | Default EBS encryption | Monitored region | FAIL |

## Remediation Priorities

- **IAM-03 (AWS account):** Configure the defined IAM password policy baseline.
- **EC2-01 (Monitored region):** Enable default EBS encryption in the monitored region.

## Evaluation Errors

No evaluation errors were recorded.

## Scope and Limitations

- Results represent a point-in-time assessment.
- Only explicitly configured resources are evaluated.
- Raw evidence and infrastructure identifiers are excluded.
- Errors do not constitute passing controls.
- Results do not establish SOC 2 certification.
