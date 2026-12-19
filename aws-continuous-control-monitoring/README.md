# AWS Continuous Control Monitoring

An automated cloud security monitoring system that evaluates
AWS security configurations, collects verifiable evidence,
detects configuration drift, and validates remediation.

Built using Terraform, Python, Boto3, GitHub Actions,
IAM, OpenID Connect, and Amazon S3.

## Project Status

| Component | Status |
|---|---|
| Infrastructure deployment | Implemented |
| Automated control evaluation | Operational |
| Federated CI/CD authentication | Operational |
| Evidence collection and verification | Operational |
| Controlled failure and recovery | Validated |
| Historical reporting | Operational |
| Automated regression testing | 225 tests passing |
| Daily monitoring | Configured |
| 14-day observation period | Pending completion |

## Business Problem

Cloud infrastructure changes continuously. Manual security
reviews and periodic evidence collection can leave gaps
between configuration changes and their detection.

Organizations need automated mechanisms to evaluate security
controls, identify configuration drift, collect evidence,
and verify that remediation restores the expected state.

This project implements a scoped AWS solution to demonstrate
how these requirements can be addressed through infrastructure
engineering and security automation.

## Project Origin

- Target employer: Cape
- Target role: GRC Engineer
- Project inspiration: GRC Engineering Club — Get Hired #9

[Original job reference](https://speedrun-talent-network.com/jobs/grc-engineer-cape-f52e2052)

The challenge focuses on automating security control monitoring
and evidence collection across technical environments.

This implementation addresses the AWS portion of that
requirement through a dedicated cloud monitoring system.

It is an independent portfolio project, not an implementation
commissioned, reviewed, or endorsed by Cape.

## Engineering Results

The initial implementation was validated through four live
AWS assessments on December 13, 2026.

| Metric | Result |
|---|---:|
| Unique security controls | 10 |
| Evaluations per assessment | 18 |
| Automated tests passing | 225 |
| Verified manual assessments | 5 |
| Total recorded evaluations | 90 |
| Evaluation errors | 0 |
| Latest validated pass rate | 100% |

### Historical Assessment Results

| Assessment | Pass | Fail | Error | Pass Rate |
|---|---:|---:|---:|---:|
| Initial baseline | 16 | 2 | 0 | 88.89% |
| Account remediation | 18 | 0 | 0 | 100.00% |
| Controlled configuration drift | 17 | 1 | 0 | 94.44% |
| Terraform recovery | 18 | 0 | 0 | 100.00% |

These results represent actual point-in-time AWS assessments,
not simulated monitoring data.

The manual assessments are separate from the required
14-day scheduled monitoring observation period.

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

Infrastructure provisioning, monitoring, remediation, and
evidence retrieval use distinct operational responsibilities.

GitHub Actions authenticates through OIDC and receives
short-lived AWS credentials rather than storing permanent
AWS access keys.

## Technology Stack

| Technology | Responsibility |
|---|---|
| AWS | Cloud infrastructure |
| Terraform | Infrastructure as Code |
| Python 3.14 | Control evaluation and reporting |
| Boto3 | AWS API integration |
| GitHub Actions | Automated testing and scheduled execution |
| IAM | Authorization and trust boundaries |
| OIDC | Federated authentication |
| Amazon S3 | Evidence storage |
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

Ten unique controls produce eighteen evaluations because
each of the four S3 controls evaluates three separate buckets.

### Evaluation States

| State | Meaning |
|---|---|
| PASS | Observed configuration meets the defined requirement |
| FAIL | Observed configuration violates the requirement |
| ERROR | Evaluation could not be completed reliably |
| N/A | Control is not applicable |

Evaluation errors are not interpreted as passing controls.

Not-applicable evaluations are excluded from the pass-rate
denominator.

## Infrastructure Engineering

Terraform manages the project infrastructure, including:

- Three dedicated S3 buckets for evidence, control testing,
  and CloudTrail logs.
- S3 public access blocking.
- Server-side encryption.
- Bucket versioning.
- HTTPS-only bucket policies.
- Evidence and log lifecycle policies.
- Multi-region CloudTrail configuration.
- GitHub OIDC identity provider.
- Restricted monitoring role and inline permissions.

The monitoring role uses a separately administered IAM
permissions boundary.

Administrative bootstrap resources and account-wide security
settings are managed outside the project Terraform lifecycle.

No running EC2 instances, NAT gateways, or customer-managed
KMS keys are required.

## Security Automation Workflow

1. GitHub Actions initiates a scheduled or manual execution.
2. The automated regression suite runs.
3. The monitoring job authenticates to AWS through OIDC.
4. The expected AWS account and role identity are validated.
5. Python evaluates the configured security controls.
6. Timestamped JSON evidence is generated.
7. SHA-256 integrity information is calculated and verified.
8. Evidence is uploaded to the versioned S3 evidence bucket.
9. A sanitized assessment summary is published.
10. Execution status distinguishes findings from operational
    failures.

The daily schedule is configured for 13:17 UTC.

GitHub Actions scheduled execution is best-effort and may
experience delays or missed runs.

### Execution Outcomes

| Exit Code | Meaning |
|---|---|
| 0 | Assessment completed without failures or errors |
| 1 | Assessment completed with security findings |
| 2 | Operational or evaluation error |

Security findings are reported without treating successful
detection as a monitoring system failure.

Operational errors cause the monitoring workflow to fail.

## Evidence Engineering

Each assessment generates structured JSON evidence containing:

- Unique assessment identifier.
- UTC execution timestamps.
- Assessment scope.
- Control evaluation results.
- Observed configuration details.
- Remediation guidance.
- Assessment summary.

Evidence integrity is supported through:

- Local SHA-256 checksum files.
- S3 SHA-256 object checksums.
- SHA-256 object metadata.
- Conditional object creation.
- S3 version identifiers.
- Independent version-specific retrieval and verification.

Raw evidence remains private.

Published reports exclude configured AWS infrastructure
identifiers and raw evaluation details.

Checksums establish integrity against recorded digest values.
They do not independently establish authenticity or prevent
an authorized identity from replacing evidence.

S3 versioning is not equivalent to immutable storage.

## Controlled Failure and Recovery

A deliberate configuration change was introduced exclusively
on the dedicated control-testing bucket.

The following sequence was validated:

1. Establish a healthy security baseline.
2. Suspend versioning on the test bucket.
3. Detect infrastructure drift through Terraform.
4. Execute the monitoring workflow.
5. Confirm that S3-03 reports a failure for the test bucket.
6. Confirm that the evidence and logging buckets remain healthy.
7. Restore the expected configuration using Terraform.
8. Execute the monitoring workflow again.
9. Verify that all eighteen evaluations pass.
10. Independently retrieve and verify the resulting evidence.

The control pass rate changed from 100% to 94.44% and
returned to 100% following remediation.

This demonstrates detection, infrastructure reconciliation,
and remediation verification without modifying the evidence
storage bucket.

[Detailed remediation records](docs/remediation.md)

## Identity and Access Management

The implementation separates three operational identities.

| Identity | Responsibility |
|---|---|
| Provisioning role | Deploy and reconcile project infrastructure |
| Monitoring role | Evaluate controls and write evidence |
| Authorized evidence reader | Retrieve and verify stored evidence |

The monitoring role is restricted through:

- Repository-specific OIDC trust.
- Immutable GitHub repository and owner identifiers.
- Main-branch trust conditions.
- Short-lived role sessions.
- Scoped AWS API permissions.
- An independently administered permissions boundary.

The lab demonstrates separation of operational duties
through distinct identities controlled by one operator.

It does not establish independent organizational oversight.

## Historical Reporting

The historical reporting engine retrieves stored evidence
using an authorized AWS identity separate from the monitoring
role.

It validates object versions, content lengths, encryption,
SHA-256 checksums, assessment identifiers, and account scope.

Assessment metrics are recalculated from individual control
results rather than trusting stored summary totals.

Duplicate assessment identifiers and malformed records
are rejected.

The reporting engine generates:

- Historical Markdown reports.
- Machine-readable CSV reports.
- Control pass-rate history.
- Historical security findings.
- Evaluation error summaries.

Historical reports are generated on demand.

## Repository Structure

```text
job-driven-engineering/
├── .github/
│   └── workflows/
├── README.md
└── aws-continuous-control-monitoring/
    ├── README.md
    ├── controls/
    ├── docs/
    ├── evidence/
    │   └── samples/
    ├── reports/
    ├── src/
    │   └── checks/
    ├── terraform/
    ├── tests/
    └── requirements.txt
```

Raw evidence, local reports, Terraform state, temporary
credentials, and local environment files are excluded
from source control.

## Local Testing

Prerequisites:

- Python 3.14
- Git
- Terraform
- AWS CLI
- GitHub CLI
- An authorized AWS environment for live assessments

Run the automated tests:

```bash
cd aws-continuous-control-monitoring

python3.14 -m venv .venv
source .venv/bin/activate

python -m pip install -r requirements.txt
python -m pip check
python -m pytest -q
```

The regression suite uses synthetic data and simulated AWS
API responses. Running these tests does not require deploying
AWS infrastructure.

Expected baseline: 172 passing tests.

## Technical Documentation

| Document | Purpose |
|---|---|
| [Architecture](docs/architecture.md) | System design and component relationships |
| [Requirements](docs/requirements.md) | Scope and acceptance criteria |
| [Control Mapping](docs/control-mapping.md) | Control objectives and framework alignment |
| [Security](docs/security.md) | Trust boundaries and security limitations |
| [Deployment](docs/deployment.md) | Infrastructure deployment and configuration |
| [Operations](docs/operations.md) | Monitoring, reporting, and troubleshooting |
| [Remediation](docs/remediation.md) | Security findings and recovery validation |
| [Incidents](docs/incidents.md) | Authentication incident investigation |

## Production Considerations

A production implementation would additionally require:

- Multi-account and multi-region assessment coverage.
- Centralized security and logging accounts.
- Protected remote Terraform state.
- Dedicated read-only evidence auditor identities.
- Immutable evidence retention where required.
- Cryptographic evidence signing.
- Independent approval and review processes.
- Alerting and incident management integration.
- Monitoring of missed or delayed assessments.
- Exception management and risk acceptance workflows.
- Supply-chain security and dependency governance.
- Disaster recovery and operational ownership.

The current implementation deliberately limits scope
and infrastructure expenditure while demonstrating the
underlying engineering patterns.

## Engineering Lessons

- Desired infrastructure configuration and observed cloud
  configuration must be evaluated independently.
- Authentication and authorization failures require different
  investigation approaches.
- Federated identity trust conditions must match actual
  identity-provider claims.
- Missing permissions must not produce false passing results.
- Security findings are distinct from monitoring failures.
- Evidence integrity and evidence authenticity are separate
  security properties.
- Remediation is incomplete until the expected state has
  been independently verified.
- Automated reporting must preserve the limitations of the
  underlying assessment scope.

## Limitations

This project evaluates a defined set of technical controls
within an authorized AWS lab environment.

It does not establish comprehensive AWS security coverage,
continuous real-time compliance, or SOC 2 certification.

A 100% pass rate means that all applicable evaluations
in a particular assessment met the defined requirements.

It does not establish that the entire AWS account is secure.

The scheduled observation period remains in progress
until the required monitoring history has been collected.
