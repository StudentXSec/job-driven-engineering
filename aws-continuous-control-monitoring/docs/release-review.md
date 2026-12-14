# Security and Release Assurance Review

## 1. Executive Summary

The AWS Continuous Control Monitoring project has
completed implementation, functional testing,
infrastructure validation, security hardening,
and a targeted pre-release security review.

The project is operational in a controlled AWS
lab environment.

Release status: CONDITIONAL

Public release remains subject to completion of
scheduled monitoring validation and explicit
repository owner authorization.

## 2. Validation Results

| Validation | Result |
|---|---|
| Automated regression tests | 225 passed |
| Python dependency compatibility | Passed |
| GitHub Actions linting | Passed |
| Terraform formatting | Passed |
| Terraform configuration validation | Passed |
| Live infrastructure drift | No changes |
| Git object integrity | Passed |
| Git history exposure review | 81 objects scanned |
| Historical workflow log review | 6 runs reviewed |
| Workflow summary inspection | 6 runs reviewed |
| Action release SHA verification | 3 of 3 verified |
| Latest control assessment | 18 of 18 passed |
| Evidence integrity verification | Passed |
| CloudTrail log delivery | Confirmed |
| Repository visibility | Private |

No credential matches were identified by the
targeted repository and workflow log scans.

These results do not establish the absence of
all vulnerabilities or sensitive information.

## 3. Security Findings Register

| ID | Finding | Severity | Disposition |
|---|---|---|---|
| CCM-SEC-001 | Predictable CloudTrail name in documentation | Informational | Accepted |
| CCM-SEC-002 | Hardcoded GitHub deployment identity defaults | Low | Remediated |
| CCM-SEC-003 | Unused Terraform profile variable | Informational | Remediated |
| CCM-SEC-004 | Excessive local Terraform file permissions | Low | Remediated |
| CCM-SEC-005 | No explicit MFA condition in provisioner trust | Low | Accepted for lab |
| CCM-SEC-006 | Broad inherited IAM user S3 permissions | Medium | Partially mitigated |

Severity classifications are contextual lab
risk assessments rather than formal CVSS scores.

### CCM-SEC-001

Three historical Git blobs contain the same
predictable CloudTrail naming reference.

Contextual inspection confirmed that all three
matches represent the same documentation content.

No credential or account identifier was identified
in these matches.

The previously accepted informational disposition
remains applicable.

### CCM-SEC-006
| CCM-SEC-007 | Job-wide OIDC token permissions | Low | Proposed acceptance for lab |
| CCM-SEC-008 | Python dependencies not hash-pinned | Low | Proposed acceptance for lab |
| CCM-SEC-009 | Limited diagnostic log visibility | Informational | Documented |
| CCM-SEC-010 | Unprotected main branch | Medium | Remediation pending public release |

Project bucket policies explicitly restrict direct
IAM user access to designated read operations.

Positive and negative authorization tests confirmed
the intended project-level restrictions.

Monitoring and CloudTrail delivery remained
operational following the change.

Inherited permissions outside the project remain
unchanged. This finding is partially mitigated,
not fully eliminated.

## 4. CI/CD Security Assurance

Verified safeguards include:

- GitHub OIDC federation with AWS.
- Temporary workload credentials.
- Repository and branch-specific AWS trust.
- Monitoring role permissions boundary.
- Read-only default GitHub workflow permissions.
- Restricted GitHub Actions allowlist.
- Mandatory full commit SHA pinning.
- Regression testing before monitoring execution.
- Sanitized workflow reporting.
- No raw evidence published as workflow artifacts.
- Conditional evidence writes and checksum validation.

All six existing workflow logs were reviewed
using a targeted exposure scanner.

All six workflow summaries were visually reviewed.

Five workflows completed control assessments.
One workflow failed during initial OIDC
authentication and was subsequently remediated.

Security findings are distinguished from
operational pipeline failures.

## 5. Cost and Resource Governance

At the time of review:

| Metric | Observed value |
|---|---|
| AWS account plan | Free Plan |
| AWS reported month-to-date cost | USD 0.00 |
| AWS credits remaining | USD 120.00 |
| AWS Free Plan time remaining | 166 days |
| AWS monthly budget | USD 1.00 |
| AWS actual cost alert threshold | Above USD 0.01 |
| AWS budget recipient verification | User confirmed |
| GitHub subscription | Free |
| GitHub Actions metered usage | USD 0.08 |
| GitHub included usage discount | USD 0.08 |
| GitHub billable usage | USD 0.00 |
| GitHub paid usage budgets | USD 0.00 |

Billing observations are point-in-time values.

AWS budget notifications are not hard spending
limits. Billing information may be delayed.

Budget email verification was completed, but
actual alert delivery has not been tested.

No paid plan upgrade was authorized.

## 6. Residual Risks and Limitations

The following limitations remain:

- Main branch protection is not currently enabled.
- Repository rulesets are unavailable under the
  current private repository plan.
- OIDC token permissions apply to the monitoring
  job, including dependency installation.
- Pinned dependencies do not eliminate
  software supply-chain risk.
- Local Terraform state is protected by file
  permissions rather than centralized remote state.
- Evidence checksums establish integrity
  consistency, not independent authenticity.
- Evidence storage is versioned but not immutable.
- Monitoring covers explicitly scoped resources.
- CloudTrail digest chain validation was not
  independently performed.
- Fresh-account deployment has not been
  independently reproduced.
- Targeted exposure scans are not exhaustive.
- Automated test coverage percentage has not
  been measured.
- Separation of duties is simulated using
  distinct identities operated by one person.
- Scheduled monitoring reliability remains
  unverified.

The project demonstrates security control
automation and illustrative SOC 2 control mapping.

It does not establish SOC 2 compliance,
certification, or enterprise production readiness.

## 7. Release Conditions

Before public release:

- [x] Implement ten automated security controls.
- [x] Validate eighteen resource evaluations.
- [x] Implement timestamped evidence collection.
- [x] Verify evidence checksums.
- [x] Demonstrate controlled configuration drift.
- [x] Remediate and retest the failed control.
- [x] Complete automated regression testing.
- [x] Validate deployed Terraform configuration.
- [x] Review historical repository exposure.
- [x] Review historical workflow logs and summaries.
- [x] Review IAM permissions and trust boundaries.
- [x] Review cloud and CI/CD spending controls.
- [x] Configure daily scheduled monitoring.
- [ ] Optimize portfolio presentation.
- [ ] Complete fourteen days of scheduled monitoring.
- [ ] Review public repository security settings.
- [ ] Obtain explicit repository owner authorization.

## 8. Release Decision

Engineering implementation is complete.

The project remains operational in a private
repository during the scheduled observation period.

Public release is not yet authorized.

Outstanding release conditions must be evaluated
before changing repository visibility.