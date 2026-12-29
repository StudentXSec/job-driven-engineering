# Continuous Control Monitoring — Architecture

## 1. Architecture Overview

The AWS Continuous Control Monitoring system evaluates
cloud security configurations, generates structured evidence,
detects configuration drift, and maintains historical
assessment records.

The architecture separates five functional responsibilities:

- Infrastructure provisioning.
- Federated authentication and authorization.
- Automated security control evaluation.
- Evidence collection and storage.
- Independent evidence verification and reporting.

The implementation operates within an authorized AWS lab
environment with deliberately constrained infrastructure
and operational costs.

## 2. Architecture Diagram

```mermaid
flowchart TD
    subgraph GitHub["GitHub Automation"]
        TR[Manual or Scheduled Trigger]
        UT[Automated Regression Tests]
        OIDC[GitHub OIDC Token]
        TR --> UT
        UT --> OIDC
    end

    subgraph Identity["AWS Identity Boundary"]
        STS[AWS STS]
        MR[CCM-Monitor Role]
        PB[Permissions Boundary]
        STS --> MR
        PB -.-> MR
    end

    subgraph Assessment["Control Evaluation"]
        PE[Python Control Engine]
        IAM[IAM Account Configuration]
        CT[CloudTrail Configuration]
        S3[S3 Configuration]
        EC2[EC2 and Network Configuration]
        PE --> IAM
        PE --> CT
        PE --> S3
        PE --> EC2
    end

    subgraph Evidence["Evidence Storage"]
        JSON[Timestamped JSON]
        HASH[SHA-256 Verification]
        EB[Evidence Bucket]
        TB[Test Bucket]
        LB[CloudTrail Log Bucket]
        JSON --> HASH
        HASH --> EB
    end

    subgraph Reporting["Reporting"]
        SR[Sanitized Assessment Summary]
        ER[Authorized Evidence Reader]
        HV[Historical Verification Engine]
        HR[Markdown and CSV Reports]
        ER -->|Retrieve evidence| EB
        ER --> HV
        HV --> HR
    end

    OIDC --> STS
    MR --> PE
    PE --> JSON
    PE --> SR
    CT -->|Deliver logs| LB
    S3 -.-> EB
    S3 -.-> TB
    S3 -.-> LB

    PR[CCM-Provisioner Role] --> TF[Terraform]
    TF --> EB
    TF --> TB
    TF --> LB
    TF --> MR
    TF --> CT
```

## 3. Technology Stack

| Component | Technology |
|---|---|
| Cloud provider | AWS |
| Primary assessment region | us-east-1 |
| Infrastructure as Code | Terraform |
| Programming language | Python 3.14 |
| AWS SDK | Boto3 |
| Automated testing | pytest |
| CI/CD | GitHub Actions |
| Federated authentication | OpenID Connect |
| Temporary credentials | AWS STS |
| Evidence storage | Amazon S3 |
| Activity logging | AWS CloudTrail |
| Evidence integrity | SHA-256 |
| Version control | Git and GitHub |

## 4. Infrastructure Architecture

### 4.1 Amazon S3

Three dedicated buckets separate operational responsibilities.

| Bucket | Purpose |
|---|---|
| Evidence bucket | Store timestamped assessment evidence |
| Test bucket | Support controlled configuration failure testing |
| CloudTrail bucket | Store AWS activity logs and digest files |

All three buckets are configured with:

- Bucket owner enforced object ownership.
- All four public access blocking settings enabled.
- SSE-S3 encryption using AES-256.
- Bucket versioning.
- Bucket policies denying insecure transport.

The evidence and CloudTrail buckets additionally use
lifecycle policies to manage storage retention.

Current object expiration is configured for 90 days.
Noncurrent object expiration is configured for 30 days.
Incomplete multipart uploads are aborted after seven days.

Versioning and lifecycle policies do not establish
immutable evidence retention.

### 4.2 CloudTrail

Terraform provisions a dedicated multi-region CloudTrail
trail with:

- Management event logging.
- Read and write management events.
- Global service events.
- Log file validation.
- Active logging.
- Delivery to the dedicated CloudTrail bucket.

The CloudTrail bucket policy restricts service delivery
to the designated trail.

The monitoring engine evaluates the configured trail,
logging status, management event coverage, and expected
destination.

Log delivery status and the presence of delivered S3
objects were separately inspected during implementation.

The automated control does not independently validate
every delivered log file or the CloudTrail digest chain.

### 4.3 EC2 and Networking

No running EC2 instances are required.

The monitoring engine evaluates:

- EBS encryption by default in the configured region.
- Security group rules permitting unrestricted inbound
  SSH or RDP access.

EBS encryption by default applies to new volumes and
does not establish encryption of every existing volume.

Network evaluation is limited to the defined administrative
port exposure checks.

### 4.4 Account-Level Security

The system evaluates:

- Root account MFA.
- Root account access key presence.
- IAM account password policy.

The account password policy and regional EBS encryption
default are administered outside the project Terraform
lifecycle.

Changes to these settings require separate authorization
because their effects extend beyond individual project
resources.

## 5. Identity and Trust Architecture

### 5.1 Operational Identities

| Identity | Responsibility |
|---|---|
| Account administrator | Bootstrap privileged resources and authorize account-level changes |
| CCM-Provisioner | Provision and reconcile scoped project infrastructure |
| CCM-Monitor | Evaluate controls and upload assessment evidence |
| Authorized evidence reader | Retrieve and independently verify evidence |

These identities demonstrate separation of operational
responsibilities within a single-operator lab.

They do not constitute independent organizational
separation of duties.

### 5.2 Provisioning Role

The provisioning role is assumed by an authorized
AWS identity.

Its permissions are scoped to project infrastructure
and required discovery operations.

The provisioning role can create the monitoring role
only with the designated permissions boundary.

The provisioning role is not granted unrestricted IAM
administration, permission to modify its own policies,
or permission to remove the monitoring role boundary.

The administrative bootstrap resources are maintained
outside the project Terraform lifecycle.

### 5.3 Monitoring Role

The monitoring role is designed to:

- Read required IAM account configuration.
- Read designated CloudTrail configuration.
- Inspect project S3 bucket configuration.
- Inspect regional EC2 security configuration.
- Upload assessment evidence to the designated S3 prefix.

The role is not granted infrastructure remediation
permissions or evidence deletion permissions.

An independently administered permissions boundary
limits the maximum identity-based permissions available
to the monitoring role.

The boundary does not independently grant permissions.

### 5.4 GitHub OIDC Federation

GitHub Actions authenticates to AWS using OpenID Connect.

The monitoring role trust policy restricts federation
using:

- The GitHub Actions OIDC provider.
- The AWS STS audience.
- The designated GitHub repository.
- Immutable GitHub owner and repository identifiers.
- The main branch reference.

The workflow requests a 900-second AWS role session.

Permanent AWS access keys are not stored in GitHub.

The workflow validates the expected AWS account and
assumed monitoring role before executing assessments.

### 5.5 Evidence Retrieval Identity

Historical reporting uses an authorized AWS identity
separate from the monitoring role.

The existing lab identity has broader S3 permissions
than a dedicated production evidence auditor would require.

A production deployment should use a separately scoped,
read-only evidence retrieval role.

## 6. Application Architecture

| Module | Responsibility |
|---|---|
| config.py | Load and validate runtime configuration |
| aws_client.py | Manage AWS SDK clients |
| models.py | Define structured control evaluation results |
| checks/iam.py | Evaluate IAM account controls |
| checks/s3.py | Evaluate S3 bucket controls |
| checks/cloudtrail.py | Evaluate CloudTrail controls |
| checks/ec2.py | Evaluate EC2 and network controls |
| engine.py | Orchestrate and summarize evaluations |
| evidence.py | Generate and verify local evidence |
| storage.py | Upload evidence to S3 |
| reporting.py | Generate sanitized assessment summaries |
| main.py | Coordinate assessment execution |
| history.py | Validate and aggregate historical assessments |
| history_main.py | Retrieve evidence and generate historical reports |

The control engine separates service-specific evaluation
logic from execution orchestration, evidence handling,
storage, and reporting.

This separation supports maintainability and isolated
automated testing.

## 7. Control Evaluation Architecture

Ten unique controls produce eighteen evaluations
per assessment.

| Service | Unique Controls | Evaluations |
|---|---:|---:|
| IAM | 3 | 3 |
| CloudTrail | 1 | 1 |
| S3 | 4 | 12 |
| EC2 and networking | 2 | 2 |
| Total | 10 | 18 |

Each S3 control evaluates all three project buckets.

The engine validates the expected control identifiers
and resource coverage for each evaluation.

Unexpected evaluation failures are represented as
ERROR rather than PASS.

### Evaluation States

| State | Interpretation |
|---|---|
| PASS | Observed state meets the defined requirement |
| FAIL | Observed state violates the requirement |
| ERROR | Evaluation could not be completed reliably |
| N/A | Control is not applicable |

Pass rate is calculated as:

PASS / (PASS + FAIL + ERROR) × 100

Not-applicable evaluations are excluded from the
denominator.

An assessment containing only not-applicable results
does not establish a passing security baseline.

## 8. Automated Execution Workflow

```mermaid
flowchart TD
    A[Workflow Trigger] --> B[Run Regression Tests]
    B --> C{Tests Passed?}
    C -->|No| X[Workflow Failure]
    C -->|Yes| D[Authenticate Through OIDC]
    D --> E[Validate AWS Identity]
    E --> F[Evaluate Security Controls]
    F --> G[Generate JSON Evidence]
    G --> H[Verify Local SHA-256]
    H --> I[Upload Evidence to S3]
    I --> J[Publish Sanitized Summary]
    J --> K{Execution Outcome}
    K -->|No findings| L[Successful Assessment]
    K -->|Security findings| M[Successful Assessment with Warning]
    K -->|Operational error| X
```

The workflow supports manual execution and daily
scheduled execution at 13:17 UTC.

The automated regression suite executes before the
monitoring job.

The monitoring job uses pinned GitHub Actions
dependencies and restricted workflow permissions.

Security findings are distinguished from monitoring
system failures.

An operational error causes the workflow to fail.

Scheduled execution is best-effort and does not guarantee
that every intended assessment will occur.

## 9. Evidence Architecture

### 9.1 Evidence Generation

Each assessment produces a structured JSON document
containing:

- Schema version.
- Unique assessment identifier.
- UTC start and completion timestamps.
- Assessment scope.
- Individual control results.
- Observed configuration details.
- Remediation guidance.
- Assessment summary.

The assessment identifier combines a UTC timestamp
with a randomly generated UUID.

Local evidence is written using restrictive file
permissions and exclusive file creation.

### 9.2 Integrity Verification

```mermaid
flowchart LR
    A[JSON Evidence] --> B[SHA-256 Digest]
    B --> C[Local Checksum File]
    A --> D[S3 Upload]
    B --> D
    D --> E[S3 Object Checksum]
    D --> F[SHA-256 Metadata]
    D --> G[Object Version ID]
    E --> H[Independent Retrieval]
    F --> H
    G --> H
    H --> I[Recalculate SHA-256]
    I --> J[Compare Recorded Digests]
```

The upload process verifies the local evidence checksum
before submitting the evidence to S3.

The S3 upload uses:

- Explicit SHA-256 object checksum.
- SHA-256 object metadata.
- Conditional object creation.
- Expected bucket owner validation.
- SSE-S3 encryption.

The returned S3 checksum is compared with the
locally calculated checksum.

Independent retrieval validates the selected object
version and recalculates its SHA-256 digest.

Checksums establish integrity relative to recorded
digest values.

They do not independently establish authorship,
authenticity, completeness, or immutability.

### 9.3 Evidence Protection

Raw evidence contains internal infrastructure details
and remains excluded from public source control.

The monitoring role can write evidence only to its
designated storage prefix.

S3 versioning supports recovery and version-specific
retrieval but does not prevent all authorized
modifications or deletions.

## 10. Historical Reporting Architecture

The historical reporting engine operates separately
from the monitoring workflow.

It retrieves the latest visible versions of assessment
objects and verifies:

- Expected bucket ownership.
- Object version identifiers.
- Content length.
- Configured encryption.
- SHA-256 metadata.
- S3 SHA-256 object checksum.
- Assessment identifier.
- AWS account scope.

The aggregation engine validates assessment structure,
expected control counts, resource evaluation uniqueness,
supported evaluation states, and timestamp ordering.

It rejects duplicate assessment identifiers and
recalculates metrics from individual evaluation results.

Stored summary totals are not treated as authoritative.

The reporting engine generates:

- Chronological Markdown reports.
- Machine-readable CSV reports.
- Historical control pass rates.
- Historical security findings.
- Evaluation error summaries.

Reports exclude raw evaluation details and configured
AWS infrastructure identifiers.

Historical reporting is currently executed on demand.

It does not independently establish that every scheduled
assessment occurred or that no evidence was removed.

## 11. Failure and Recovery Architecture

```mermaid
flowchart TD
    A[Healthy Baseline] --> B[Authorized Test Configuration Change]
    B --> C[Observed Infrastructure Drift]
    C --> D[Terraform Plan]
    C --> E[Automated Control Assessment]
    E --> F[Failure Evidence]
    D --> G[Approved Terraform Apply]
    G --> H[Restored Configuration]
    H --> I[Repeat Assessment]
    I --> J[Verified Recovery Evidence]
```

The controlled failure exercise suspended versioning
on the dedicated test bucket.

The monitoring engine detected the expected S3-03
failure without reporting failures for the evidence
or CloudTrail buckets.

Terraform restored the desired configuration.

A subsequent assessment confirmed recovery.

Both failure and recovery evidence were independently
retrieved and verified.

The monitoring role does not automatically remediate
detected configuration failures.

## 12. Infrastructure State Management

Terraform manages the desired configuration of
project-owned infrastructure.

Terraform state records managed resource information
and remains excluded from source control.

The lab uses local Terraform state.

Terraform plan compares desired configuration with
observed infrastructure to identify required changes.

The security monitoring engine evaluates live AWS
configuration independently of Terraform state.

This separation allows security findings to be detected
even when infrastructure changes occur outside Terraform.

Production deployments should use protected remote
state with appropriate access controls, encryption,
locking, versioning, and recovery procedures.

## 13. Security Boundaries

| Boundary | Enforcement Mechanism |
|---|---|
| GitHub to AWS | OIDC trust policy |
| Monitoring permissions | Scoped IAM policy and permissions boundary |
| Infrastructure modification | Separate provisioning identity |
| Evidence write scope | Restricted S3 object prefix |
| Public S3 access | Public access blocking |
| Data in transit | HTTPS-only bucket policies |
| Data at rest | SSE-S3 encryption |
| Evidence disclosure | Git exclusions and sanitized reporting |
| Deliberate failure testing | Dedicated test resource |
| Account-level changes | Separate administrative authorization |

IAM identity policies and permissions boundaries are
not substitutes for reviewing applicable resource
policies and other authorization mechanisms.

The architecture does not claim absolute isolation
from privileged administrators.

## 14. Design Decisions

| Decision | Rationale | Trade-off |
|---|---|---|
| Terraform | Reproducible infrastructure | Requires protected state |
| GitHub Actions | Low-overhead automation | Best-effort scheduling |
| OIDC | Avoid permanent CI/CD AWS credentials | Requires accurate trust configuration |
| Python and Boto3 | Transparent control logic | Requires code maintenance |
| Three S3 buckets | Separate evidence, logging, and testing | Additional resource management |
| SHA-256 | Detect evidence corruption | Does not prove authenticity |
| SSE-S3 | Encryption without customer-managed key overhead | Less granular key administration |
| Local Terraform state | Reduce lab complexity | Limited collaboration and recovery |
| Manual remediation | Preserve authorization boundaries | Slower remediation |
| On-demand historical reporting | Avoid unnecessary automation complexity | Requires operator execution |
| Regional assessment scope | Constrain implementation complexity | Incomplete regional coverage |
| No running EC2 instances | Minimize infrastructure costs | Limited workload-level assessment |

## 15. Cost Architecture

The system deliberately avoids:

- Running EC2 instances.
- NAT gateways.
- Customer-managed KMS keys.
- Dedicated database services.
- Persistent application servers.
- Additional dashboard infrastructure.

Potential usage costs include:

- S3 object storage.
- S3 API requests.
- CloudTrail-related usage.
- GitHub Actions execution.

Lifecycle policies constrain evidence and log retention.

AWS billing, available credits, and GitHub Actions usage
must be reviewed throughout the observation period.

Budget notifications are not hard spending limits.

The implementation does not guarantee zero cost.

## 16. Production Architecture Considerations

A production deployment would additionally consider:

- AWS Organizations integration.
- Multi-account and multi-region assessments.
- Centralized security and logging accounts.
- Dedicated read-only evidence auditor roles.
- Protected remote Terraform state.
- Immutable evidence retention.
- Cryptographic evidence signing.
- Independent change authorization.
- Automated alerting and incident management.
- Monitoring of missed or delayed assessments.
- Exception management and risk acceptance.
- Supply-chain security controls.
- Dependency vulnerability management.
- Disaster recovery and operational ownership.

These capabilities are outside the current lab scope.

## 17. Implementation Status

Implementation baseline: December 13, 2026.
Operational validation reviewed: December 29, 2026.

| Component | Status |
|---|---|
| Terraform infrastructure | Deployed |
| Monitoring role | Operational |
| GitHub OIDC authentication | Validated |
| Automated control engine | Operational |
| S3 evidence storage | Operational |
| Independent evidence verification | Validated |
| Controlled failure detection | Validated |
| Terraform recovery | Validated |
| Historical reporting | Validated |
| Automated regression suite | 225 tests passing |
| Verified manual assessments | 5 |
| Verified scheduled assessments | 15 |
| Total verified assessments | 20 |
| Daily monitoring schedule | Configured |
| Fourteen-day observation period | Concluded with documented coverage gap |
| Public repository release | Pending security review |

## 18. Architecture Limitations

This implementation demonstrates automated technical
control monitoring within a defined AWS lab environment.

It does not establish:

- Comprehensive AWS security coverage.
- Continuous real-time assessment.
- Complete evidence authenticity.
- Immutable evidence retention.
- Independent organizational separation of duties.
- Production readiness.
- SOC 2 certification or formal compliance attestation.

Assessment results must be interpreted within the
documented control definitions, resource scope,
execution timestamps, and authorization boundaries.
