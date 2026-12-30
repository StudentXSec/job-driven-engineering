
# AWS Continuous Control Monitoring

An automated AWS security monitoring system that evaluates cloud configurations, detects control failures, collects verifiable evidence, and validates remediation through infrastructure engineering and security automation.

**Status:** Implementation and operational validation complete\
**Validation cutoff:** December 28, 2026\
**Evidence and financial review:** December 29, 2026

## Engineering Results

| Metric | Result |
|---|---:|
| Unique security controls | 10 |
| Evaluations per assessment | 18 |
| Automated tests passing | 225 |
| Verified assessments | 20 |
| Manual assessments | 5 |
| Scheduled assessments | 15 |
| Total control evaluations | 360 |
| Passing evaluations | 357 |
| Failed evaluations | 3 |
| Evaluation errors | 0 |
| Historical pass rate | 99.17% |
| Scheduled pass rate | 100% |
| Latest assessment pass rate | 100% |
| Evidence integrity verification | 20/20 |

## Business Problem and Project Origin

Manual cloud security reviews leave gaps between configuration changes and their detection. Organizations need automated control evaluation, reliable evidence collection, and verified remediation.

- **Target employer:** Cape
- **Target role:** GRC Engineer
- **Project inspiration:** GRC Engineering Club — Get Hired #9

[Original job reference](https://speedrun-talent-network.com/jobs/grc-engineer-cape-f52e2052)

This independent portfolio project addresses the AWS portion of the challenge. It was not commissioned, reviewed, or endorsed by Cape.

## System Architecture

```mermaid
flowchart TD
    GH[GitHub Actions] --> UT[Automated Tests]
    UT --> OIDC[GitHub OIDC]
    OIDC --> IAM[Restricted IAM Monitoring Role]
    IAM --> PE[Python Control Engine]

    PE --> AC[AWS Account Configuration]
    PE --> S3[S3 Bucket Configuration]
    PE --> CT[CloudTrail Configuration]
    PE --> EC2[EC2 and Network Configuration]

    PE --> EV[Timestamped JSON Evidence]
    EV --> SHA[SHA-256 Integrity Verification]
    SHA --> EB[Versioned S3 Evidence Bucket]

    PE --> SR[Sanitized Assessment Summary]

    ER[Authorized Evidence Reader] --> EB
    ER --> HV[Historical Evidence Verification]
    HV --> HR[Markdown and CSV Reports]

    TF[Terraform] --> INF[AWS Project Infrastructure]
    INF -.-> IAM
    INF -.-> S3
    INF -.-> CT
```

## Technology Stack

| Technology | Responsibility |
|---|---|
| AWS | Cloud infrastructure |
| Terraform | Infrastructure as Code |
| Python 3.14 and Boto3 | Control evaluation and AWS API integration |
| GitHub Actions | Automated testing and scheduled execution |
| IAM and OIDC | Authorization and federated authentication |
| Amazon S3 | Versioned evidence storage |
| CloudTrail | AWS API activity logging |
| SHA-256 | Evidence integrity verification |
| pytest | Automated regression testing |

## Automated Security Controls

| ID | Control | Scope |
|---|---|---|
| IAM-01 | Root MFA enabled | AWS account |
| IAM-02 | No root access keys | AWS account |
| IAM-03 | IAM password policy baseline | AWS account |
| LOG-01 | CloudTrail logging configuration | Designated trail |
| S3-01 | Public access blocking | Three project buckets |
| S3-02 | Default encryption at rest | Three project buckets |
| S3-03 | Bucket versioning | Three project buckets |
| S3-04 | Secure transport enforcement | Three project buckets |
| NET-01 | Restricted inbound SSH and RDP | Scoped region |
| EC2-01 | EBS encryption by default | Scoped region |

Four S3 controls evaluate three dedicated buckets, producing 18 resource-level evaluations across 10 unique controls.

Evaluation states distinguish PASS, FAIL, ERROR, and N/A. Errors are never interpreted as passing controls.

## Infrastructure and Security Engineering

- Terraform-managed infrastructure with dedicated evidence, testing, and CloudTrail buckets.
- S3 public access protection, encryption, versioning, HTTPS enforcement, and lifecycle policies.
- Multi-region CloudTrail configuration with log file validation enabled.
- Repository-specific, main-branch GitHub OIDC trust using immutable repository and owner identifiers.
- Short-lived AWS role sessions without permanent AWS access keys in CI/CD.
- Scoped monitoring permissions and a separately administered IAM permissions boundary.
- Distinct provisioning, monitoring, and evidence retrieval identities.

Administrative bootstrap resources and account-wide security settings are managed outside the project Terraform lifecycle.

Operational separation is demonstrated through distinct identities controlled by one operator, not independent organizational oversight.

## Automated Monitoring Workflow

1. GitHub Actions initiates a scheduled or manual execution.
2. Automated regression tests run.
3. OIDC authentication establishes a short-lived AWS session.
4. The expected AWS account and role are validated.
5. Python evaluates the configured security controls.
6. Timestamped JSON evidence is generated and hashed.
7. Evidence is uploaded to versioned S3 storage with checksum validation.
8. A sanitized assessment summary is published.

Security findings are distinguished from operational failures. An assessment can successfully detect a control violation without being classified as a monitoring system failure.

## Detection, Remediation and Recovery

| Assessment | Pass | Fail | Error | Pass rate |
|---|---:|---:|---:|---:|
| Initial stored baseline | 16 | 2 | 0 | 88.89% |
| Account remediation | 18 | 0 | 0 | 100% |
| Controlled configuration failure | 17 | 1 | 0 | 94.44% |
| Terraform recovery | 18 | 0 | 0 | 100% |
| Access-hardening validation | 18 | 0 | 0 | 100% |
| Scheduled assessments (15) | 270 | 0 | 0 | 100% |

The initial assessment identified IAM password policy and default EBS encryption findings. Both were remediated and successfully retested.

A deliberate suspension of S3 versioning on the dedicated test bucket demonstrated control failure detection. Terraform restored the desired configuration, and subsequent monitoring confirmed recovery.

The evidence and CloudTrail buckets were not subjected to the deliberate failure.

[Detailed remediation records](docs/remediation.md)

## Operational Validation

The original observation window covered December 14–27, 2026, using a daily schedule configured for 13:17 UTC.

- 14 scheduled assessments within the original observation window.
- 13 distinct local calendar dates covered.
- One supplemental scheduled assessment on December 28.
- All 270 scheduled control evaluations passed.
- No evaluation errors across the 20 verified assessments.

GitHub Actions did not execute on December 14 Houston time and executed twice on December 16. The exact cause of the scheduling irregularity was not established.

The results demonstrate sustained scheduled monitoring, not uninterrupted daily coverage or real-time compliance.

## Evidence Engineering

Each assessment produces timestamped JSON evidence with control results, observed configurations, assessment scope, and remediation guidance.

Evidence integrity is supported through local SHA-256 checksums, S3 object checksums, conditional object creation, version identifiers, and separate-identity retrieval and verification.

All 20 stored assessment records were independently verified using an authorized evidence reader. Historical metrics were recalculated from individual control results.

Original evidence and version metadata were preserved in a restricted archive outside the repository.

- [Sanitized evidence samples](evidence/samples/README.md)
- [Final assessment report](reports/final-assessment.md)

Checksums establish integrity against recorded digest values, not independent authenticity. S3 versioning is not immutable storage.

## Financial Assurance

| Metric | Result |
|---|---:|
| AWS account-level gross usage | $0.06 |
| GitHub repository-level gross usage | $0.26 |
| Combined gross metered usage | $0.32 |
| Out-of-pocket expenditure | $0.00 |

Financial figures were reviewed on December 29, 2026, before final monthly invoice settlement.

AWS promotional credits and GitHub included usage covered the observed expenditure. No running EC2 instances, NAT gateways, or customer-managed KMS keys were required.

AWS costs represent account-level usage rather than isolated project expenditure.

[Financial assurance report](reports/financial-assurance.md)

## Local Testing

From the repository root:

```bash
cd aws-continuous-control-monitoring

python3.14 -m venv .venv
source .venv/bin/activate

python -m pip install -r requirements.txt
python -m pip check
python -m pytest -q
```

Expected regression baseline: **225 passing tests**.

The regression suite uses synthetic data and simulated AWS API responses. Running the tests does not require AWS infrastructure or credentials.

Live deployment requires Terraform, AWS CLI, GitHub CLI, and an authorized AWS environment.

[Deployment instructions](docs/deployment.md)

## Technical Documentation

| Document | Purpose |
|---|---|
| [Architecture](docs/architecture.md) | System design and component relationships |
| [Requirements](docs/requirements.md) | Scope and acceptance criteria |
| [Control Mapping](docs/control-mapping.md) | Control objectives and framework alignment |
| [Security](docs/security.md) | Trust boundaries and security limitations |
| [Deployment](docs/deployment.md) | Infrastructure deployment |
| [Operations](docs/operations.md) | Monitoring, reporting, and troubleshooting |
| [Remediation](docs/remediation.md) | Findings and recovery validation |
| [Incidents](docs/incidents.md) | Authentication incident investigation |
| [Release Review](docs/release-review.md) | Security assurance and residual risks |

## Infrastructure Lifecycle Status

**Completed | Operationally Tested | Decommissioned**

The AWS infrastructure was intentionally retired on December 29, 2026, following operational validation, security assurance, and public portfolio release.

- Project-specific AWS resources and IAM roles removed.
- Scheduled monitoring disabled and repository secrets removed.
- Assessment evidence, CloudTrail logs, and historical Terraform artifacts preserved in three recovery-tested encrypted archives.
- Reusable Terraform configuration retained and validated.
- Combined reported AWS and GitHub metered usage: $0.33, fully covered by credits and included usage at closeout.

No active deployment is maintained. Financial figures are preliminary, and AWS usage is account-wide.

See the [Infrastructure Decommissioning and Final Assurance](docs/decommissioning.md) report for retirement procedures, evidence preservation, financial assurance, and residual risks.

## Engineering Lessons

- Desired infrastructure state and observed security configuration require separate validation.
- Federated identity trust conditions must match actual identity-provider claims.
- Missing permissions must not produce false passing results.
- Security findings and monitoring failures are distinct operational outcomes.
- Remediation is incomplete until recovery has been verified.
- Scheduled automation requires monitoring of execution reliability.
- Evidence integrity and authenticity are separate security properties.

## Production Considerations and Limitations

A production implementation would require broader account and regional coverage, protected remote Terraform state, centralized logging, stronger evidence retention and signing, independent approval processes, missed-run alerting, dependency governance, and disaster recovery.

The current implementation evaluates explicitly configured resources within an authorized AWS lab environment.

A 100% control pass rate does not establish that the entire AWS account is secure. Control mappings are illustrative and do not constitute SOC 2 certification or a formal compliance attestation.

---

**Build. Automate. Secure.**

Engineering by Chris Charles | StudentX
