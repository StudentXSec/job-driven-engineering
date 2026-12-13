
# Continuous Control Monitoring — Architecture

## 1. Architecture Overview

The system evaluates AWS security configurations,
generates structured compliance evidence, and maintains
a historical record of control effectiveness.

The architecture separates infrastructure provisioning,
control evaluation, evidence storage, and reporting.

## 2. Technology Stack

| Component | Technology |
|---|---|
| Cloud provider | AWS |
| Region | us-east-1 |
| Infrastructure as Code | Terraform |
| Programming language | Python 3.14 |
| AWS SDK | Boto3 |
| Automated testing | pytest |
| CI/CD | GitHub Actions |
| Federated authentication | OpenID Connect |
| Evidence storage | Amazon S3 |
| Evidence integrity | SHA-256 |
| Version control | Git and GitHub |

## 3. Architecture Diagram

```mermaid
flowchart TD
    A[GitHub Actions] -->|OIDC| B[AWS IAM Monitoring Role]
    B --> C[Python Monitoring Engine]
    C -->|Read configurations| D[AWS Infrastructure]
    C -->|Write evidence| E[S3 Evidence Bucket]
    C --> F[Sanitized Control Reports]
    G[Terraform] -->|Provision| D
    G -->|Provision| E
    G -->|Configure| B
```

## 4. Infrastructure Components

### IAM

- GitHub OIDC identity provider.
- Dedicated monitoring role.
- Least-privilege monitoring policy.
- Restricted repository and branch trust conditions.
- Separate administrative provisioning identity.

### Amazon S3

- Dedicated evidence storage bucket.
- Dedicated control-testing bucket.
- Server-side encryption.
- Public access blocking.
- Bucket versioning.
- HTTPS-only access policies.

### CloudTrail

- Evaluate existing trail configuration.
- Provision a trail only if required and approved.
- Verify active logging status.

### EC2 and Networking

- Evaluate EBS encryption by default.
- Inspect security group ingress rules.
- No running EC2 instances required.

## 5. Execution Workflow

1. GitHub Actions initiates a scheduled execution.
2. GitHub authenticates to AWS through OIDC.
3. AWS issues temporary role credentials.
4. Python retrieves relevant AWS configurations.
5. Control logic evaluates observed configurations.
6. The engine generates timestamped JSON evidence.
7. SHA-256 hashes are calculated.
8. Evidence is uploaded to the designated S3 bucket.
9. Sanitized results are generated for reporting.
10. Execution status reflects control evaluation results.

## 6. Security Boundaries

- Monitoring cannot modify evaluated infrastructure.
- Monitoring can write evidence only to its designated
  S3 location.
- Remediation requires a separate authorized identity.
- Raw evidence remains private.
- No permanent AWS access keys are stored in GitHub.
- Deliberate control failures are restricted to
  designated test resources.

## 7. Design Decisions

| Decision | Rationale |
|---|---|
| Terraform | Reproducible infrastructure |
| GitHub Actions | Scheduled automation with minimal overhead |
| OIDC | Temporary credentials without stored AWS keys |
| Python and Boto3 | Transparent and extensible control logic |
| Separate S3 buckets | Isolate evidence from failure testing |
| JSON evidence | Machine-readable and auditable records |
| SHA-256 | Evidence integrity verification |
| Single-region scope | Reduce complexity and cost |
| No running compute | Minimize infrastructure expenditure |

## 8. Production Considerations

A production implementation would additionally consider:

- Multi-account and multi-region monitoring.
- Centralized security and logging accounts.
- Remote Terraform state with access controls.
- Evidence retention and immutable storage.
- Cryptographic evidence signing.
- Alerting and incident management integration.
- Exception management and risk acceptance.
- Automated remediation with approval workflows.
- Independent security review of IAM policies.
- Monitoring of the monitoring system itself.

## 9. Cost Management

- Avoid unnecessary compute resources.
- Minimize storage and API requests.
- Review existing AWS resources before provisioning.
- Establish evidence retention policies.
- Verify service pricing before deployment.
- Document infrastructure teardown procedures.

## 10. Implementation Status

Architecture proposed. Infrastructure deployment,
permission validation, cost verification, and control
testing remain pending.
