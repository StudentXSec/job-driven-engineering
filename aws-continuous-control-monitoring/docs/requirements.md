# Continuous Control Monitoring — Requirements

## 1. Project Objective

Design and implement an automated continuous control
monitoring system for AWS infrastructure that evaluates
security configurations, collects timestamped evidence,
detects control failures, and supports remediation
verification.

The implementation must demonstrate measurable engineering
outcomes through automated testing, live infrastructure
assessments, and documented recovery procedures.

## 2. Business Context

| Attribute | Description |
|---|---|
| Target employer | Cape |
| Target role | GRC Engineer |
| Project inspiration | GRC Engineering Club — Get Hired #9 |
| Implementation | AWS continuous control monitoring |
| Environment | Authorized AWS lab |

[Original job reference](https://speedrun-talent-network.com/jobs/grc-engineer-cape-f52e2052)

The project translates employer requirements for automated
control monitoring and evidence collection into a functional
cloud engineering solution.

The implementation addresses the AWS portion of the
broader employer requirements.

It does not implement monitoring across every cloud,
CI/CD, or SaaS environment.

## 3. Technical Scope

| Component | Requirement |
|---|---|
| Cloud provider | AWS |
| Primary assessment region | us-east-1 |
| Infrastructure as Code | Terraform |
| Monitoring engine | Python and Boto3 |
| Automation | GitHub Actions |
| Authentication | IAM and GitHub OIDC |
| Evidence storage | Amazon S3 |
| Evidence format | JSON |
| Integrity verification | SHA-256 |
| Historical reporting | Markdown and CSV |
| Monitoring frequency | Daily |
| Observation period | Minimum 14 days |

## 4. Security Control Requirements

| ID | Control | Expected State |
|---|---|---|
| IAM-01 | Root MFA | Enabled |
| IAM-02 | Root access keys | None present |
| IAM-03 | IAM password policy | Meets defined lab baseline |
| LOG-01 | CloudTrail logging | Designated trail meets logging requirements |
| S3-01 | Public access blocking | All four settings enabled |
| S3-02 | Default encryption | Approved encryption configured |
| S3-03 | Bucket versioning | Enabled |
| S3-04 | Secure transport | Insecure HTTP denied |
| NET-01 | Administrative network access | No unrestricted inbound SSH or RDP |
| EC2-01 | EBS encryption by default | Enabled in scoped region |

Each of the four S3 controls evaluates three project
buckets, resulting in eighteen evaluations across ten
unique controls.

Detailed control definitions and framework alignment
are documented in control-mapping.md.

## 5. Functional Requirements

| ID | Requirement |
|---|---|
| FR-01 | Evaluate ten defined AWS security controls |
| FR-02 | Evaluate live AWS configuration |
| FR-03 | Generate timestamped JSON evidence |
| FR-04 | Calculate and verify SHA-256 evidence checksums |
| FR-05 | Store assessment evidence in Amazon S3 |
| FR-06 | Support scheduled daily assessments |
| FR-07 | Support manually triggered assessments |
| FR-08 | Distinguish control findings from evaluation errors |
| FR-09 | Generate sanitized assessment summaries |
| FR-10 | Detect an intentionally introduced control failure |
| FR-11 | Verify recovery following authorized remediation |
| FR-12 | Retrieve and verify historical evidence |
| FR-13 | Generate historical Markdown and CSV reports |
| FR-14 | Collect a minimum of fourteen days of scheduled results |

## 6. Security Requirements

| ID | Requirement |
|---|---|
| SR-01 | No permanent AWS credentials stored in GitHub |
| SR-02 | Federated authentication through GitHub OIDC |
| SR-03 | Scoped monitoring permissions |
| SR-04 | Separate provisioning and monitoring identities |
| SR-05 | Monitoring role cannot remediate evaluated resources |
| SR-06 | Evidence storage encrypted at rest |
| SR-07 | Public access blocked for project buckets |
| SR-08 | Insecure transport denied for project buckets |
| SR-09 | Terraform state excluded from source control |
| SR-10 | Raw evidence excluded from public materials |
| SR-11 | Deliberate failure restricted to a designated test resource |
| SR-12 | Monitoring role constrained by a permissions boundary |
| SR-13 | Historical evidence retrieved through a separate identity |
| SR-14 | Temporary privileged access revoked after authorized use |

## 7. Operational Requirements

| ID | Requirement |
|---|---|
| OR-01 | Infrastructure managed through Terraform |
| OR-02 | Automated regression tests executed before monitoring |
| OR-03 | Operational errors produce unsuccessful workflow outcomes |
| OR-04 | Security findings remain distinguishable from workflow failures |
| OR-05 | Evidence and log retention policies configured |
| OR-06 | Infrastructure expenditure constrained |
| OR-07 | Remediation actions documented |
| OR-08 | Deployment and operational procedures documented |
| OR-09 | Publication materials reviewed for sensitive information |

## 8. Evaluation States

| State | Definition |
|---|---|
| PASS | Observed configuration satisfies the requirement |
| FAIL | Observed configuration violates the requirement |
| ERROR | Evaluation could not be completed reliably |
| N/A | Control is not applicable to the evaluated resource |

Missing permissions must never be interpreted as PASS.

Evaluation errors must remain visible in assessment
summaries and historical reports.

Not-applicable evaluations are excluded from the
pass-rate denominator.

## 9. Evidence Requirements

Each assessment document must contain:

- Schema version.
- Unique assessment identifier.
- UTC start and completion timestamps.
- Assessment scope.
- Individual control identifiers.
- Evaluated resource identifiers.
- Evaluation results.
- Observed configuration evidence.
- Remediation guidance where applicable.
- Assessment summary.

Expected configuration is defined by the control logic
and supporting control documentation.

Integrity verification applies to the complete serialized
assessment document rather than an independent hash
for every individual evaluation.

Local checksum files, S3 object checksums, object metadata,
and version-specific retrieval support evidence verification.

Raw evidence must not be published.

## 10. Functional Requirements Traceability

Implementation baseline: December 13, 2026.

| ID | Implementation Artifact | Validation | Status |
|---|---|---|---|
| FR-01 | src/checks/, src/engine.py | Ten controls and eighteen evaluations | Verified |
| FR-02 | src/aws_client.py | Live AWS assessments | Verified |
| FR-03 | src/evidence.py | Timestamped assessment documents | Verified |
| FR-04 | src/evidence.py, src/storage.py | Local and S3 checksum verification | Verified |
| FR-05 | terraform/s3.tf, src/storage.py | 20 verified stored assessments | Verified |
| FR-06 | GitHub Actions workflow | Daily schedule and 15 scheduled assessments | Verified |
| FR-07 | GitHub Actions workflow | Successful manual executions | Verified |
| FR-08 | src/models.py, src/engine.py | Regression tests and workflow outcomes | Verified |
| FR-09 | src/reporting.py | Sanitized assessment summaries | Verified |
| FR-10 | src/checks/s3.py | Controlled S3-03 failure | Verified |
| FR-11 | terraform/s3.tf | Terraform recovery and successful retest | Verified |
| FR-12 | src/history_main.py | Independent evidence retrieval | Verified |
| FR-13 | src/history.py | Markdown and CSV acceptance testing | Verified |
| FR-14 | GitHub Actions and S3 | Fourteen-day window; 13 distinct local dates covered | Partially met |

## 11. Security Requirements Traceability

| ID | Implementation Artifact | Validation | Status |
|---|---|---|---|
| SR-01 | GitHub Actions configuration | OIDC-based authentication | Implemented |
| SR-02 | terraform/iam.tf | Successful federated role assumption | Verified |
| SR-03 | terraform/iam.tf | Scoped IAM policy and live execution | Implemented |
| SR-04 | IAM bootstrap and monitoring role | Distinct operational identities | Verified |
| SR-05 | Monitoring IAM policy and boundary | Policy design review | Implemented |
| SR-06 | terraform/s3.tf | S3 encryption evaluations | Verified |
| SR-07 | terraform/s3.tf | Public access block evaluations | Verified |
| SR-08 | S3 and CloudTrail bucket policies | Secure transport evaluations | Verified |
| SR-09 | Repository .gitignore | State exclusion checks | Verified |
| SR-10 | Repository .gitignore and reporting modules | Raw evidence exclusion and sanitization checks | Verified |
| SR-11 | Dedicated test bucket | Controlled failure exercise | Verified |
| SR-12 | IAM bootstrap and terraform/iam.tf | Boundary configured on monitoring role | Implemented |
| SR-13 | src/history_main.py | Separate identity evidence retrieval | Verified |
| SR-14 | IAM administrative change records | Temporary trust remediation policy removed | Verified |

Implemented indicates that a requirement is represented
in the deployed configuration or application.

Verified indicates that supporting validation evidence
has been observed.

These classifications do not imply exhaustive security
testing of every possible authorization path.

## 12. Operational Requirements Traceability

| ID | Implementation Artifact | Validation | Status |
|---|---|---|---|
| OR-01 | terraform/ | Successful deployment and reconciliation | Verified |
| OR-02 | GitHub Actions workflow, tests/ | Automated test execution | Verified |
| OR-03 | src/main.py and workflow | Exit handling and observed authentication failure | Partially verified |
| OR-04 | GitHub Actions workflow | Successful workflow with detected findings | Verified |
| OR-05 | Terraform lifecycle policies | Deployed retention configuration | Implemented |
| OR-06 | Cost-conscious architecture and budgets | Financial assurance review completed | Verified at review date |
| OR-07 | docs/remediation.md | Documented changes and recovery | Verified |
| OR-08 | Deployment and operations documentation | Documentation and reproducibility review | Pending |
| OR-09 | Sanitization and repository review | Final publication review | Pending |

## 13. Validation Results

### Automated Regression Testing

| Metric | Result |
|---|---:|
| Existing control and application tests | 139 |
| Historical reporting tests | 33 |
| Evidence sanitization tests | 53 |
| Total passing tests | 225 |
| Failed tests | 0 |

Test count represents executed automated test cases,
not a measured code coverage percentage.

### Live Assessment Results

| Assessment | Pass | Fail | Error | Pass Rate |
|---|---:|---:|---:|---:|
| Initial baseline | 16 | 2 | 0 | 88.89% |
| Account remediation | 18 | 0 | 0 | 100.00% |
| Controlled configuration drift | 17 | 1 | 0 | 94.44% |
| Terraform recovery | 18 | 0 | 0 | 100.00% |
| Access-hardening validation | 18 | 0 | 0 | 100.00% |
| Scheduled assessments (15) | 270 | 0 | 0 | 100.00% |
| Total | 357 | 3 | 0 | 99.17% |

All 20 stored assessments were retrieved and verified
using a separate evidence-reading identity.

Five manual assessments are excluded from scheduled
monitoring coverage calculations.

See the [final assessment report](../reports/final-assessment.md)
for the complete assessment history.

### Historical Reporting Acceptance Tests

| Validation | Result |
|---|---|
| Historical assessments validated | 20 of 20 |
| Total recorded evaluations | 360 |
| Unique assessment identifiers | Verified |
| Historical metrics | Verified |
| Sensitive identifier checks | 10 of 10 passed |
| Generated report Git exclusion | Verified |

Sanitization checks cover known infrastructure identifiers
and do not constitute exhaustive data-loss prevention.

## 14. Acceptance Criteria

- [x] Ten automated security controls.
- [x] Eighteen evaluations per assessment.
- [x] Live AWS configuration assessment.
- [x] Timestamped JSON evidence.
- [x] SHA-256 evidence integrity verification.
- [x] Versioned S3 evidence storage.
- [x] Daily monitoring schedule configured.
- [x] Intentionally introduced control failure.
- [x] Successful detection of the failure.
- [x] Documented remediation and successful retesting.
- [x] Automated regression testing.
- [x] Historical reporting.
- [x] Temporary privileged access cleanup.
- [x] Successful scheduled execution verified.
- [ ] Minimum fourteen days of daily monitoring coverage (partially met: 13 of 14 local dates covered).
- [x] Complete deployment documentation.
- [ ] Deployment reproducibility review.
- [x] Complete operational documentation.
- [ ] Final publication security review.
- [ ] Authorized public repository release.

Acceptance criteria remain open until supporting
evidence has been collected and reviewed.

## 15. Requirements Change Record

| Change | Rationale |
|---|---|
| Dedicated CloudTrail bucket | Separate activity logs from assessment evidence |
| Monitoring permissions boundary | Constrain delegated monitoring permissions |
| Immutable GitHub OIDC subject identifiers | Match actual repository identity claims |
| Historical Markdown and CSV reporting | Support assessment trend analysis |
| Independent evidence retrieval | Verify stored evidence outside the monitoring execution |
| Account-level remediation outside Terraform | Preserve administrative authorization boundaries |

These refinements were introduced during implementation
to improve security, reliability, and operational clarity.

## 16. Scope Limitations

This project demonstrates automated technical control
monitoring within an authorized AWS lab.

It does not constitute:

- A SOC 2 audit or certification.
- Comprehensive AWS security coverage.
- Continuous real-time monitoring.
- Immutable evidence retention.
- Independent organizational separation of duties.
- A production-ready enterprise compliance platform.

Evidence hashes support integrity verification but
do not independently establish evidence authenticity.

Scheduled monitoring history must be evaluated separately
from manually triggered assessments.

Missing assessments must not be interpreted as evidence
of compliance.
