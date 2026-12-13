
# Continuous Control Monitoring — Requirements

## 1. Project Objective

Design and implement an automated continuous control
monitoring system for AWS infrastructure that evaluates
security configurations, collects timestamped evidence,
detects control failures, and supports remediation
verification.

## 2. Business Context

Target Role: GRC Engineer
Target Employer: Cape
Project Inspiration: GRC Engineering Club — Get Hired #9

Translate employer requirements for automated control
monitoring into a functional, reproducible cloud
engineering solution.

## 3. Technical Scope

- Cloud provider: AWS
- Primary region: us-east-1
- Infrastructure as Code: Terraform
- Monitoring engine: Python and Boto3
- Automation: GitHub Actions
- Authentication: IAM and GitHub OIDC
- Evidence storage: Amazon S3
- Evidence format: JSON
- Integrity verification: SHA-256
- Monitoring frequency: Daily
- Evidence collection period: Minimum 14 days

## 4. Security Control Matrix

| ID | Control | Expected State |
|---|---|---|
| IAM-01 | Root MFA | Enabled |
| IAM-02 | Root access keys | None present |
| IAM-03 | IAM password policy | Meets defined baseline |
| LOG-01 | CloudTrail logging | Scoped trail actively logging |
| S3-01 | Public access blocking | All four settings enabled |
| S3-02 | Encryption at rest | Approved encryption enabled |
| S3-03 | Bucket versioning | Enabled |
| S3-04 | Secure transport | Unencrypted HTTP denied |
| NET-01 | Administrative network access | No unrestricted inbound SSH or RDP |
| EC2-01 | EBS encryption by default | Enabled in scoped region |

## 5. Control Evaluation States

- PASS: Observed configuration satisfies the requirement.
- FAIL: Observed configuration violates the requirement.
- ERROR: Evaluation could not be completed reliably.
- NOT_APPLICABLE: Control is not applicable to the
  evaluated resource, with documented justification.

Missing permissions must never be interpreted as PASS.

## 6. Evidence Requirements

Each evaluation must record:

- Control identifier
- Resource identifier
- Expected configuration
- Observed configuration
- Evaluation result
- UTC timestamp
- Execution identifier
- Evidence integrity hash
- Error details, when applicable

Raw evidence must not be published to the public repository.

## 7. Security Requirements

- No permanent AWS credentials in source control.
- Least-privilege monitoring permissions.
- Separate provisioning and monitoring identities.
- Short-lived CI/CD credentials through GitHub OIDC.
- Encrypted evidence storage.
- Public access prohibited for evidence storage.
- Terraform state excluded from public source control.
- Sanitized evidence samples for portfolio publication.

## 8. Acceptance Criteria

- Ten automated security control checks.
- Scheduled daily execution.
- Timestamped JSON evidence.
- SHA-256 evidence integrity verification.
- Minimum 14 days of monitoring results.
- At least one intentionally introduced control failure.
- Successful detection of the failure.
- Documented remediation and successful retesting.
- Reproducible infrastructure deployment.
- Automated tests for control evaluation logic.
- Public-facing technical documentation.

## 9. Scope Limitations

This project demonstrates automated technical control
monitoring. It does not constitute a SOC 2 audit,
certification, or comprehensive compliance assessment.

Daily evaluations provide periodic visibility rather
than uninterrupted real-time monitoring.

Evidence hashes support integrity verification but do
not independently establish evidence authenticity.
