# Security Findings and Remediation History

## 1. Purpose

This document records security findings, authorized infrastructure changes, remediation activities, and subsequent validation performed during the AWS Continuous Control Monitoring project.

All activities were conducted within an authorized AWS lab environment.

## 2. Assessment History

| Date (UTC) | Workflow | Passed | Failed | Errors | Pass Rate |
|---|---|---:|---:|---:|---:|
| 2026-12-13 | #2 — Initial baseline | 16 | 2 | 0 | 88.89% |
| 2026-12-13 | #3 — Remediated baseline | 18 | 0 | 0 | 100% |
| 2026-12-13 | #4 — Controlled failure | 17 | 1 | 0 | 94.44% |
| 2026-12-13 | #5 — Recovery | 18 | 0 | 0 | 100% |

## 3. CHG-001 — IAM Password Policy Remediation

**Control:** IAM-03

**Finding:** No custom IAM account password policy was configured.

**Remediation:**

- Minimum password length of 14 characters.
- Uppercase, lowercase, numeric, and special character requirements.
- Password reuse prevention of 24 passwords.
- No mandatory periodic password expiration.
- Users permitted to change their own passwords.

**Authorization:** Approved by the AWS account owner.

**Implementation:** AWS administrative console.

**Validation:** AWS API verification and successful automated reassessment in workflow #3.

**Status:** Closed.

## 4. CHG-002 — EBS Default Encryption Remediation

**Control:** EC2-01

**Finding:** Default EBS encryption was disabled in the monitored AWS region.

**Remediation:** Enabled default EBS encryption in us-east-1 using the existing AWS-managed EBS encryption key.

**Authorization:** Approved by the AWS account owner.

**Implementation:** AWS administrative console.

**Validation:** AWS API verification and successful automated reassessment in workflow #3.

**Limitation:** Default encryption does not retroactively encrypt existing volumes.

**Status:** Closed.

## 5. CHG-003 — Controlled S3 Versioning Regression

**Control:** S3-03

**Objective:** Validate the monitoring system's ability to detect an actual security configuration regression and confirm successful remediation.

### Authorization and Safety

- Explicit account owner approval obtained.
- Dedicated test bucket selected.
- No existing object versions or delete markers identified.
- Evidence and CloudTrail buckets excluded from modification.
- Healthy security baseline established before testing.

### Controlled Failure

S3 versioning was temporarily suspended on the test bucket using the AWS CLI.

The Terraform desired configuration remained unchanged.

Terraform detected one in-place configuration change, with no additions or deletions proposed.

### Detection

Workflow #4 independently identified the failed S3-03 control using the restricted monitoring role.

Results:

- 17 passed evaluations.
- 1 failed evaluation.
- 0 evaluation errors.
- 94.44% pass rate.
- Evidence persistence confirmed.

The evidence and CloudTrail bucket versioning controls continued to pass.

### Remediation

A saved Terraform recovery plan was generated and applied.

Results:

- 0 resources added.
- 1 resource changed.
- 0 resources destroyed.

The AWS API confirmed that test bucket versioning was enabled.

### Recovery Validation

Workflow #5 independently confirmed successful remediation.

Results:

- 18 passed evaluations.
- 0 failed evaluations.
- 0 evaluation errors.
- 100% pass rate.
- Evidence persistence confirmed.

A subsequent Terraform plan reported no remaining configuration drift.

### Evidence Verification

Failure and recovery evidence were independently retrieved from versioned S3 storage using a separate AWS identity.

Verification included:

- Object version identification.
- Content length validation.
- Encryption at rest verification.
- SHA-256 metadata comparison.
- S3 checksum comparison.
- Assessment identity validation.
- Expected control outcome validation.

All verification checks passed.

**Status:** Closed.

## 6. Operational Observations

During the controlled failure exercise, Terraform encountered expired temporary AWS credentials.

The credentials were refreshed through the authorized provisioning profile, and Terraform successfully resumed operation.

No permanent AWS access keys were introduced.

GitHub Actions monitoring authentication remained separate from the local provisioning session.

## 7. Separation of Duties

The project distinguishes between the following operational responsibilities:

- Account Owner: Authorizes administrative and security-impacting changes.
- Cloud Infrastructure Engineer: Implements and reconciles infrastructure.
- GRC Engineer: Evaluates controls, validates evidence, and documents findings.

These responsibilities were simulated by one operator using distinct AWS identities and permission scopes. This does not constitute independent personnel oversight.

## 8. Evidence Assurance Limitations

SHA-256 verification establishes consistency between retrieved evidence and stored checksum references.

It does not independently establish authorship, non-repudiation, or immutability.

S3 versioning provides version history but does not constitute immutable evidence storage.

Monitoring results represent point-in-time assessments of explicitly scoped resources and do not establish SOC 2 certification or organization-wide compliance.