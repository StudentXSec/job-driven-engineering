# Continuous Control Monitoring — Security Architecture

## 1. Purpose

This document describes the security architecture,
trust boundaries, threat model, implemented safeguards,
and residual risks of the AWS Continuous Control
Monitoring system.

The monitoring infrastructure is itself a security-sensitive
system because its assessment results may influence
operational and governance decisions.

Compromise of the monitoring system could undermine
the reliability of the evidence it produces.

## 2. Security Objectives

The architecture is designed to:

- Prevent unnecessary administrative privilege.
- Avoid permanent AWS credentials in CI/CD.
- Restrict federated access to the intended repository.
- Separate monitoring from remediation authority.
- Protect assessment evidence against unauthorized access.
- Detect evidence corruption and unexpected modification.
- Preserve visibility into evaluation failures.
- Reduce software supply chain exposure.
- Limit infrastructure expenditure.
- Document residual security risks.

## 3. Protected Assets

| Asset | Security Priority |
|---|---|
| GitHub repository | Integrity and availability |
| Workflow definitions | Integrity and authenticity |
| AWS IAM trust policies | Integrity and authorization |
| Temporary AWS credentials | Confidentiality |
| Terraform configuration | Integrity |
| Terraform state | Confidentiality and integrity |
| Raw assessment evidence | Confidentiality and integrity |
| CloudTrail logs | Integrity and availability |
| Historical assessment reports | Integrity |
| AWS account administrative access | Confidentiality and authorization |

## 4. Threat Modeling Methodology

The project uses a qualitative STRIDE-based threat model.

| Category | Description |
|---|---|
| Spoofing | Impersonation of a trusted identity |
| Tampering | Unauthorized modification of information |
| Repudiation | Inability to establish accountability |
| Information disclosure | Unauthorized information exposure |
| Denial of service | Disruption of system availability |
| Elevation of privilege | Unauthorized acquisition of permissions |

Threats are evaluated against the implemented architecture
and documented safeguards.

Residual risk ratings are qualitative engineering judgments
rather than measured probabilities or formal organizational
risk acceptance decisions.

## 5. Trust Boundaries

```mermaid
flowchart TD
    subgraph Local["Local Administrative Boundary"]
        Operator["Authorized Operator"]
        CLI["AWS CLI and Terraform"]
        State["Local Terraform State"]
        Operator --> CLI
        CLI --> State
    end

    subgraph GitHub["GitHub Trust Boundary"]
        Repo["Source Repository"]
        Actions["GitHub Actions Runner"]
        OIDC["GitHub OIDC Provider"]
        Repo --> Actions
        Actions --> OIDC
    end

    subgraph AWS["AWS Account Trust Boundary"]
        STS["AWS STS"]
        Provisioner["CCM-Provisioner"]
        Monitor["CCM-Monitor"]
        Boundary["Monitor Permissions Boundary"]
        APIs["AWS Configuration APIs"]
        Evidence["S3 Evidence Bucket"]
        Test["S3 Test Bucket"]
        Logs["S3 CloudTrail Bucket"]

        STS --> Monitor
        Boundary -. constrains .-> Monitor
        Monitor --> APIs
        Monitor --> Evidence
        Provisioner --> Evidence
        Provisioner --> Test
        Provisioner --> Logs
    end

    CLI --> Provisioner
    OIDC --> STS
```

The diagram represents logical trust relationships.

It does not imply unrestricted access between
connected components.

## 6. Identity and Access Architecture

### 6.1 Account Administrator

The AWS account administrator is responsible for:

- Initial IAM bootstrap.
- Administrative role authorization.
- Permissions boundary management.
- Account-wide security configuration.
- Approval of sensitive infrastructure changes.

Administrative access is not used for routine
monitoring execution.

Root access is restricted operationally to necessary
administrative activities.

The root account is protected by MFA and has no
root access keys.

### 6.2 Local Engineering Identity

The local engineering identity authenticates through
the AWS CLI login mechanism.

Temporary credentials are used for authorized
engineering operations.

The identity assumes CCM-Provisioner when elevated
project infrastructure permissions are required.

The local identity retains broader S3 permissions
than a dedicated evidence reader would require.

This is a documented lab limitation.

### 6.3 Provisioning Role

Role: CCM-Provisioner.

Responsibilities:

- Project infrastructure discovery.
- Terraform infrastructure deployment.
- Authorized infrastructure configuration changes.
- Configuration drift remediation.

The role is scoped to project resources where
supported by the relevant AWS APIs.

Selected account and regional discovery operations
require wildcard resource scope.

The role does not have unrestricted administrative
permissions.

Its delegated IAM permissions are constrained to
the designated monitoring role and OIDC provider.

The role is not authorized to modify its own
permissions or the monitoring permissions boundary.

### 6.4 Monitoring Role

Role: CCM-Monitor.

Responsibilities:

- Read required AWS configuration.
- Evaluate defined security controls.
- Write assessment evidence to the designated
  evidence bucket prefix.

The role is not intended to:

- Remediate evaluated infrastructure.
- Modify IAM trust policies.
- Change security group rules.
- Modify account password policies.
- Disable CloudTrail.
- Change bucket versioning.
- Delete assessment evidence.
- Retrieve historical evidence.

The monitoring role has both an identity policy
and a permissions boundary.

### 6.5 Evidence Verification Identity

Historical evidence retrieval is performed through
a separate authorized AWS identity.

The evidence verification process does not use
the monitoring role.

This separation reduces the need to grant the
automated monitoring process additional storage
permissions.

A production implementation should replace the
existing broad local S3 permissions with a
dedicated evidence reader role.

### 6.6 Separation of Duties

The lab uses distinct operational identities
controlled by one human operator.

This demonstrates technical separation of permissions,
but not independent organizational separation of duties.

Production environments should assign independent
approval, provisioning, monitoring, and evidence
review responsibilities.

## 7. Federated Authentication

GitHub Actions authenticates to AWS through OIDC.

The authentication process is:

1. GitHub Actions requests an OIDC identity token.
2. AWS STS evaluates the configured trust relationship.
3. AWS validates the token audience and subject.
4. AWS issues temporary role credentials.
5. The workflow uses the credentials to perform
   authorized monitoring operations.

The workflow does not require permanent AWS
access keys or secret access keys stored in GitHub.

### Trust Restrictions

The monitoring role trust policy restricts:

- The GitHub OIDC provider.
- The expected AWS STS audience.
- The intended GitHub repository identity.
- The main branch.
- Immutable repository and owner identifiers.

The implemented subject format includes immutable
GitHub identity identifiers.

This reduces dependence on mutable repository
and organization names.

The trust policy does not independently establish
that every workflow running on the trusted branch
is safe or authorized.

Repository write access and workflow integrity
remain important security dependencies.

### Credential Lifetime

The workflow requests a temporary AWS role
session lasting 900 seconds.

Short-lived credentials reduce the duration
of exposure if credentials are compromised.

They do not prevent misuse during the valid
session lifetime.

## 8. Permissions Boundary

The monitoring role uses a customer-managed
IAM permissions boundary.

The boundary constrains the permissions that
can be granted through identity-based policies.

The provisioning role is authorized to create
the designated monitoring role only with the
required boundary attached.

The provisioning role is not authorized to
modify or remove the boundary.

This design reduces the risk of unrestricted
permission expansion through delegated IAM
provisioning.

A permissions boundary does not grant permissions
by itself.

It also does not eliminate every authorization
path involving resource-based policies or
direct grants to role sessions.

Effective authorization must be evaluated across
all applicable AWS policy types.

## 9. Evidence Storage Security

### 9.1 Storage Configuration

The evidence bucket implements:

- S3 Block Public Access.
- Bucket owner enforced object ownership.
- Server-side encryption using SSE-S3.
- Bucket versioning.
- Explicit denial of insecure transport.
- Lifecycle-based retention.
- Restricted monitoring write permissions.

The evidence bucket is separate from the
CloudTrail and test buckets.

### 9.2 Evidence Write Protection

The monitoring process writes evidence under
the designated runs prefix.

Each assessment receives a unique identifier.

Evidence uploads use a conditional write
request to reduce accidental replacement
of an existing object.

The monitoring role does not receive
object deletion permissions.

Conditional writes and versioning provide
useful safeguards but do not establish
immutable storage.

A compromised monitoring process could
potentially create fabricated assessment
documents under new object keys.

### 9.3 Integrity Verification

Evidence integrity mechanisms include:

- Deterministic JSON serialization.
- SHA-256 calculation.
- Local detached checksum files.
- S3 object checksums.
- SHA-256 object metadata.
- Version-specific object retrieval.
- Independent checksum verification.

Historical reporting verifies the stored
object bytes before processing assessment data.

These mechanisms help detect corruption
and unexpected modification.

They do not independently establish
evidence authenticity.

An identity capable of generating false
evidence may also calculate a matching hash.

### 9.4 Evidence Retention

Evidence lifecycle configuration includes:

- Current object expiration after 90 days.
- Noncurrent version expiration after 30 days.
- Incomplete multipart upload cleanup after 7 days.

Retention settings are intended for the
cost-constrained lab environment.

Production retention requirements should
be determined by contractual, legal,
regulatory, and organizational needs.

S3 Object Lock is not implemented.

## 10. CI/CD Security

### 10.1 Workflow Permissions

The workflow defaults to read-only
repository content permissions.

OIDC token issuance is enabled for the
monitoring job.

The automated test job does not require
AWS federated access.

Repository checkout does not persist
GitHub credentials.

### 10.2 Dependency Security

GitHub Actions dependencies are pinned
to full commit SHA values.

Repository action settings restrict
permitted action sources.

Python dependencies are defined in
the project requirements file.

Dependency installation is followed
by a package consistency check.

Automated regression tests must pass
before the monitoring job proceeds.

These safeguards reduce but do not
eliminate software supply chain risk.

Dependency vulnerability scanning,
package hash enforcement, and software
artifact attestations are not implemented.

### 10.3 Workflow Execution

The workflow includes:

- Job execution timeouts.
- Concurrency controls.
- AWS account identity validation.
- Monitoring role identity validation.
- Sanitized assessment summaries.
- Local raw evidence cleanup.
- Explicit operational error handling.

Control findings remain distinguishable
from workflow execution failures.

A successful workflow does not necessarily
mean that every evaluated control passed.

### 10.4 Residual Runner Risk

OIDC token issuance is available within
the monitoring job.

A compromised dependency or action
executing within that job could potentially
request a token or misuse available
temporary credentials.

The IAM policy, trust restrictions,
permissions boundary, and short session
duration constrain the potential impact.

They do not establish complete runner
or dependency isolation.

## 11. Terraform Security

Terraform manages the project infrastructure
and its expected configuration.

Security safeguards include:

- Version-controlled infrastructure definitions.
- Provider dependency lock file.
- Configuration validation.
- Review of proposed infrastructure changes.
- Saved execution plans for sensitive changes.
- Post-deployment drift verification.
- Exclusion of Terraform state and plans
  from source control.

Terraform state is maintained locally.

The local state file may contain sensitive
infrastructure metadata.

Local state does not provide centralized
access auditing, independent backup,
or shared operational state management.

Production environments should use an
appropriately secured remote state backend
with access controls and state locking.

## 12. Logging and Accountability

CloudTrail records AWS management activity
through a designated multi-region trail.

The trail includes:

- Management events.
- Global service events.
- Log file validation.
- Dedicated S3 log storage.

The monitoring system evaluates the
configured logging baseline.

Initial delivery status and stored
CloudTrail objects were inspected.

Comprehensive log delivery validation
and cryptographic digest-chain validation
are not implemented.

S3 object-level data event logging is
not enabled.

Consequently, CloudTrail management
logging does not establish a complete
audit history of evidence object access.

## 13. Threat Register

| ID | Threat | STRIDE | Existing Safeguards | Residual Risk |
|---|---|---|---|---|
| T-01 | Unauthorized monitoring role assumption | Spoofing | Restricted OIDC audience and subject | Low |
| T-02 | Compromised trusted repository branch | Tampering | Restricted trust scope and action policies | High |
| T-03 | Compromised workflow dependency | Elevation of privilege | SHA-pinned actions and scoped AWS permissions | Medium |
| T-04 | Monitoring permission expansion | Elevation of privilege | IAM policy and permissions boundary | Medium |
| T-05 | Fabricated assessment evidence | Tampering | Independent retrieval and checksum verification | High |
| T-06 | Evidence version deletion | Tampering | Restricted monitoring permissions and versioning | Medium |
| T-07 | Raw evidence disclosure | Information disclosure | Private storage, encryption, and Git exclusions | Medium |
| T-08 | Missed scheduled assessment | Denial of service | Manual execution and historical reporting | Medium |
| T-09 | Loss of local Terraform state | Denial of service | Local state exclusion from Git | Medium |
| T-10 | Unauthorized account configuration change | Elevation of privilege | Distinct roles and administrative authorization | Medium |
| T-11 | Incomplete evidence access accountability | Repudiation | Management activity logging | Medium |
| T-12 | Unexpected infrastructure expenditure | Denial of service | Minimal infrastructure and billing controls | Medium |

The ratings are preliminary and specific to the
lab architecture.

They have not been independently validated
through penetration testing or a formal
organizational risk assessment.

## 14. Significant Residual Risks

### 14.1 Trusted Repository Compromise

An attacker with sufficient repository write
access could potentially modify trusted
workflow or monitoring code.

OIDC authentication establishes the configured
repository identity, not the correctness
of its source code.

Recommended production improvements:

- Protected branches.
- Required independent reviews.
- Restricted workflow modification.
- Strong account authentication.
- Dedicated deployment approval environments.

### 14.2 Evidence Authenticity

An authorized but compromised monitoring
process could generate false results
with valid checksums.

Recommended production improvements:

- Independent evidence collection.
- Cryptographic signing with independently
  governed signing authority.
- External verification of assessment
  execution provenance.
- Independent control testing.
- Immutable evidence retention.

Signing alone would not establish the
truthfulness of a compromised collector.

### 14.3 Broad Evidence Access

The local engineering identity retains
broader S3 access than necessary for
historical evidence verification.

Recommended production improvements:

- Dedicated evidence reader role.
- Explicit evidence deletion restrictions.
- Independent retention administration.
- Object-level access auditing.

### 14.4 Scheduled Monitoring Reliability

Scheduled GitHub Actions executions
may be delayed or missed.

The current system does not implement
an independent heartbeat or missed-run
alerting mechanism.

Historical reporting evaluates available
evidence but does not independently
establish schedule completeness.

Recommended production improvements:

- Expected-run reconciliation.
- Independent heartbeat monitoring.
- Operational alerting.
- Explicit assessment freshness requirements.

### 14.5 Local State Management

Loss or compromise of local Terraform
state could affect infrastructure
management and expose configuration
metadata.

Recommended production improvements:

- Encrypted remote state.
- State versioning.
- State locking.
- Restricted state access.
- Independent recovery procedures.

## 15. Security Validation Record

| Safeguard | Validation | Status |
|---|---|---|
| Root MFA | Live AWS control assessment | Verified |
| No root access keys | Live AWS control assessment | Verified |
| Federated authentication | Successful GitHub Actions role assumption | Verified |
| Immutable OIDC subject | Trust policy remediation and successful retest | Verified |
| Monitoring permissions boundary | Deployed IAM configuration | Implemented |
| Scoped monitoring permissions | Policy review and successful execution | Implemented |
| S3 public access blocking | Live AWS control assessments | Verified |
| S3 default encryption | Live AWS control assessments | Verified |
| S3 versioning | Live assessment and controlled failure | Verified |
| Secure transport policy | Live AWS control assessments | Verified |
| Evidence checksum verification | Independent object retrieval | Verified |
| Temporary administrative permission removal | IAM console verification | Verified |
| Automated regression testing | 225 passing tests | Verified |
| Terraform drift recovery | Controlled versioning restoration | Verified |
| Historical evidence reporting | 20 verified assessments | Verified |
| Complete authorization negative testing | Not performed | Pending |
| Scheduled monitoring reliability | 15 scheduled assessments; one missed local date | Partially validated |
| Publication security review | Final repository review | Pending |

Implemented safeguards must not be interpreted
as exhaustively tested security guarantees.

## 16. Cost and Availability Security

The project avoids unnecessary infrastructure
such as:

- Dedicated EC2 instances.
- NAT gateways.
- Managed databases.
- Customer-managed KMS keys.
- Additional dashboard hosting.

The design uses existing AWS services
and GitHub Actions execution capacity.

Billing controls and usage monitoring
provide additional expenditure visibility.

Budget notifications are not guaranteed
hard spending limits.

Budget email subscription verification
remains outstanding.

## 17. Security Incident Reference

The project experienced an initial OIDC
authentication failure caused by a mismatch
between the configured trust subject and
the repository's immutable identity format.

The issue was resolved through a scoped,
authorized trust policy update.

Temporary remediation permissions were
removed after successful validation.

See incidents.md for the detailed incident
record.

See remediation.md for documented control
findings and infrastructure recovery.

## 18. Security Assurance Limitations

The project demonstrates a security-conscious
monitoring architecture within an authorized
AWS lab.

It does not establish:

- Comprehensive least-privilege verification.
- Complete resistance to supply chain compromise.
- Immutable or independently authenticated evidence.
- Comprehensive AWS security coverage.
- Independent organizational separation of duties.
- Guaranteed scheduled monitoring availability.
- Formal acceptance of residual security risks.
- Production security accreditation.

These limitations are documented to distinguish
demonstrated safeguards from proposed improvements.

The project prioritizes transparent engineering
evidence over unsupported security assurances.
