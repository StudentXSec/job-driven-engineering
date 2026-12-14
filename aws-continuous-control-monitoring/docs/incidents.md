# Continuous Control Monitoring — Incident Register

## 1. Purpose

This document records significant technical incidents
encountered during implementation and operation of
the AWS Continuous Control Monitoring system.

Incident records capture observed symptoms, technical
investigation, root cause, authorized remediation,
recovery validation, and lessons learned.

The objective is to improve system reliability and
prevent recurrence rather than assign individual blame.

## 2. Incident Register

| Incident ID | Description | Date | Status |
|---|---|---|---|
| CCM-INC-001 | GitHub OIDC authentication failure | 2026-12-13 | Resolved |
| CCM-INC-002 | Terraform credential resolution failure | 2026-12-13 | Workaround implemented |

The incidents occurred during implementation of
an authorized AWS lab.

No confirmed security compromise was identified.

---

## 3. CCM-INC-001 — GitHub OIDC Authentication Failure

### 3.1 Incident Summary

| Attribute | Description |
|---|---|
| Incident ID | CCM-INC-001 |
| Date | December 13, 2026 |
| Category | Identity and authentication |
| Affected component | GitHub Actions federation with AWS |
| Affected identity | CCM-Monitor |
| Proposed severity | P2 |
| Detection mechanism | Failed GitHub Actions execution |
| Root cause | OIDC subject claim mismatch |
| Status | Resolved |

The initial automated monitoring workflow failed
during AWS federated authentication.

Automated regression testing completed successfully,
but the monitoring job could not obtain temporary
AWS credentials.

Consequently, the initial workflow did not complete
the live security assessment or upload assessment
evidence.

### 3.2 Observed Error

The AWS authentication step reported:

```text
Not authorized to perform sts:AssumeRoleWithWebIdentity
```

The failure occurred before the monitoring engine
could evaluate AWS configuration.

This was an operational authentication failure,
not a failed security control assessment.

### 3.3 Impact Assessment

| Area | Observed Impact |
|---|---|
| Automated regression tests | Successful |
| AWS federated authentication | Failed |
| Live security assessment | Not completed |
| Assessment evidence upload | Not completed |
| Existing AWS infrastructure | No confirmed adverse impact |
| Permanent AWS credentials | Not introduced |
| Evidence confidentiality | No confirmed compromise |

The initial workflow failed closed.

AWS did not issue the requested monitoring role
credentials because the configured trust conditions
were not satisfied.

### 3.4 Initial Architecture

The monitoring workflow was designed to authenticate
through GitHub OIDC and AWS STS.

The IAM trust relationship restricted access using:

- The GitHub OIDC provider.
- The expected AWS STS audience.
- The intended GitHub repository.
- The main branch.

The original subject configuration followed this
repository identity pattern:

```text
repo:OWNER/REPOSITORY:ref:refs/heads/main
```

This configuration did not match the immutable
subject format used by the actual repository.

### 3.5 Investigation

The investigation examined the following components:

| Component | Investigation Result |
|---|---|
| GitHub Actions execution | Authentication step failed |
| Automated regression tests | Passed |
| AWS OIDC provider | Expected provider configured |
| Token audience | Expected AWS STS audience configured |
| Authorized branch | main |
| Monitoring role trust policy | Original repository subject format |
| Repository OIDC configuration | Immutable subject format enabled |

The repository OIDC configuration was inspected
using the GitHub API.

```bash
gh api \
  repos/OWNER/REPOSITORY/actions/oidc/customization/sub
```

The response confirmed that immutable subject
identifiers were enabled for the repository.

A sanitized representation of the relevant
configuration is:

```json
{
  "use_default": true,
  "use_immutable_subject": true,
  "sub_claim_prefix": "repo:OWNER@OWNER_ID/REPOSITORY@REPOSITORY_ID"
}
```

Actual deployment-specific identifiers are omitted.

The investigation established that the configured
AWS trust subject did not match the repository's
configured immutable identity format.

### 3.6 Root Cause Analysis

The IAM trust policy used a repository subject
format containing the owner and repository names.

The repository was configured to use an immutable
identity format that additionally included numeric
owner and repository identifiers.

Original subject pattern:

```text
repo:OWNER/REPOSITORY:ref:refs/heads/main
```

Required subject pattern:

```text
repo:OWNER@OWNER_ID/REPOSITORY@REPOSITORY_ID:ref:refs/heads/main
```

AWS STS evaluated the configured StringEquals
condition against the repository identity claim.

The subject mismatch prevented successful
role assumption.

The observed authorization failure was consistent
with the intended security behavior of the trust
policy.

The problem was an incorrect identity configuration,
not a requirement to weaken the authentication
boundary.

### 3.7 Contributing Factors

The original implementation assumed a repository
subject format without first inspecting the
repository-specific OIDC configuration.

Terraform configuration validation confirmed
that the infrastructure definitions were valid.

However, Terraform validation could not establish
that the configured subject matched the actual
external identity provider behavior.

Automated application regression tests also did
not exercise live GitHub-to-AWS federation.

The issue therefore became visible during the
first end-to-end workflow execution.

### 3.8 Failure and Recovery Architecture

```mermaid
flowchart TD
    A["GitHub Actions"] --> B["GitHub OIDC token"]
    B --> C["AWS STS trust evaluation"]
    C --> D{"Subject matches?"}
    D -->|No| E["Role assumption denied"]
    D -->|Yes| F["Temporary credentials issued"]
    E --> G["Inspect repository OIDC configuration"]
    G --> H["Update exact trust subject"]
    H --> I["Authorized Terraform deployment"]
    I --> J["Repeat workflow execution"]
    J --> C
    F --> K["Live control assessment"]
    K --> L["S3 evidence upload"]
```

### 3.9 Remediation Design

The selected remediation preserved the existing
authentication restrictions.

Terraform was updated to support:

- Immutable GitHub owner identifiers.
- Immutable GitHub repository identifiers.
- Repository-specific subject construction.
- Exact branch restrictions.
- Exact AWS STS audience restrictions.

The relevant implementation files were:

- terraform/variables.tf
- terraform/iam.tf

The updated trust policy continued to use
StringEquals conditions.

Wildcard repository access was not introduced.

Permanent AWS access keys were not introduced.

### 3.10 Authorization Boundary

The provisioning role did not originally have
permission to modify the monitoring role's
existing trust policy.

The required administrative operation was:

```text
iam:UpdateAssumeRolePolicy
```

Rather than grant broad IAM administrative
permissions, the account administrator approved
a temporary inline policy scoped to the
CCM-Monitor role.

Temporary policy name:

```text
CCM-TemporaryTrustRemediation
```

The temporary authorization was limited to
the specific trust policy remediation.

This preserved the intended separation between
administrative authority and routine provisioning.

### 3.11 Controlled Infrastructure Change

The remediation followed a controlled
infrastructure change process.

1. Update Terraform configuration.
2. Validate the configuration.
3. Generate a saved Terraform execution plan.
4. Inspect the proposed managed resource changes.
5. Confirm that only the intended monitoring
   role trust policy would change.
6. Obtain scoped administrative authorization.
7. Apply the reviewed execution plan.
8. Verify Terraform configuration reconciliation.
9. Commit and push the corrected configuration.
10. Repeat the automated workflow execution.
11. Independently verify stored evidence.
12. Remove temporary administrative authorization.

The reviewed plan identified one managed
resource update:

```text
aws_iam_role.monitor
```

The intended change was restricted to
the assume_role_policy attribute.

No unrelated managed resource additions
or deletions were required.

### 3.12 Incident Timeline

All events occurred on December 13, 2026.

| Sequence | Event | Outcome |
|---|---|---|
| 1 | Initial workflow executed | Automated tests passed |
| 2 | AWS authentication attempted | Role assumption denied |
| 3 | AWS trust configuration reviewed | Original subject identified |
| 4 | GitHub OIDC configuration inspected | Immutable subject confirmed |
| 5 | Terraform configuration corrected | Exact subject updated |
| 6 | Saved Terraform plan reviewed | One intended resource update |
| 7 | Scoped administrative permission granted | Trust remediation authorized |
| 8 | Terraform remediation applied | Trust configuration corrected |
| 9 | Workflow executed again | Federated authentication successful |
| 10 | Live assessment completed | Evidence uploaded |
| 11 | Evidence independently retrieved | Integrity verified |
| 12 | Temporary permission removed | Administrative cleanup verified |

The timeline records the observed event sequence.

Exact timestamps are included only where
independently established.

### 3.13 Recovery Validation

The subsequent automated workflow completed
successfully.

| Validation | Result |
|---|---|
| Automated regression tests | Passed |
| AWS federated authentication | Successful |
| AWS account identity | Verified |
| Monitoring role identity | Verified |
| Unique controls | 10 |
| Resource evaluations | 18 |
| Passing evaluations | 16 |
| Failed evaluations | 2 |
| Evaluation errors | 0 |
| Assessment pass rate | 88.89% |
| Evidence upload | Confirmed |
| Independent checksum verification | Passed |

The recovered workflow completed in
approximately 46 seconds.

The two failed control evaluations were
legitimate AWS configuration findings:

- IAM-03: IAM password policy baseline.
- EC2-01: EBS encryption by default.

These findings demonstrated that the monitoring
system was functioning after authentication
recovery.

They did not represent a recurrence of
the authentication incident.

Both findings were subsequently remediated
through separately authorized changes.

See remediation.md for the corresponding
change records.

### 3.14 Evidence Verification

The recovered assessment was stored in
the designated S3 evidence bucket.

An authorized identity separate from the
monitoring role retrieved the stored object.

Validation included:

- Exact object version retrieval.
- Content length verification.
- SHA-256 checksum verification.
- S3 checksum comparison.
- Assessment identifier verification.
- Expected control inventory verification.
- Expected assessment outcome verification.

The assessment evidence was independently
verified.

This established consistency between the
retrieved evidence and its recorded checksums.

It did not independently establish the
truthfulness of every observation.

### 3.15 Temporary Permission Cleanup

After the trust policy remediation and
recovery validation, the temporary IAM
authorization was removed.

The provisioning role was inspected through
the authorized administrative console.

The remaining inline policies were:

- CCM-DiscoveryPolicy.
- CCM-ProvisioningPolicy.

The temporary trust remediation policy
was confirmed absent.

Routine provisioning permissions were
restored to their intended scope.

### 3.16 Incident Closure Criteria

- [x] Authentication failure identified.
- [x] Repository identity configuration inspected.
- [x] Root cause established.
- [x] Scoped remediation authorized.
- [x] Terraform change reviewed.
- [x] Trust configuration corrected.
- [x] Federated authentication retested.
- [x] Live assessment completed.
- [x] Evidence upload confirmed.
- [x] Independent evidence verification completed.
- [x] Temporary authorization removed.
- [x] Incident documented.

Incident status: Resolved.

### 3.17 Corrective and Preventive Actions

| ID | Action | Status |
|---|---|---|
| CAPA-001 | Support immutable GitHub identity identifiers | Implemented |
| CAPA-002 | Preserve exact OIDC subject restrictions | Implemented |
| CAPA-003 | Preserve exact audience restrictions | Implemented |
| CAPA-004 | Verify federation through live workflow execution | Verified |
| CAPA-005 | Remove temporary trust remediation permissions | Verified |
| CAPA-006 | Document repository identity discovery before deployment | Implemented |
| CAPA-007 | Add automated OIDC configuration preflight validation | Proposed |
| CAPA-008 | Require explicit deployment-specific repository identifiers | Proposed |

The proposed actions represent opportunities
for future reliability and portability improvements.

They are not represented as completed
implementation capabilities.

### 3.18 Lessons Learned

Infrastructure configuration validity does not
guarantee successful integration with an
external identity provider.

External identity assumptions should be
verified before deployment.

Authentication failures should be investigated
at the trust boundary before expanding
identity permissions.

An authorization denial can demonstrate
that a security boundary is functioning
as configured.

Temporary administrative authorization
should be scoped, reviewed, and removed
after the intended operation.

Successful recovery requires validation
of the complete execution path rather
than only the failed component.

---

## 4. CCM-INC-002 — Terraform Credential Resolution Failure

### 4.1 Incident Summary

| Attribute | Description |
|---|---|
| Incident ID | CCM-INC-002 |
| Date | December 13, 2026 |
| Category | Local authentication and deployment |
| Affected component | Terraform AWS provider |
| Proposed severity | P2 |
| Status | Workaround implemented |

The Terraform AWS provider encountered
a credential resolution failure while
using the configured named provisioning
profile.

AWS CLI authentication and direct role
assumption remained functional.

### 4.2 Observed Symptoms

Terraform reported a failure while
attempting to resolve credentials through
the configured source profile and
assumed role.

The AWS CLI could successfully verify
both the local engineering identity and
the provisioning role.

This established that the failure was
not a complete loss of AWS authentication.

### 4.3 Investigation

The investigation confirmed:

- The local AWS login was functional.
- The named provisioning profile existed.
- AWS CLI role assumption succeeded.
- The intended provisioning identity
  could be verified through AWS STS.
- Terraform could not resolve the same
  credential chain directly.

The exact underlying provider credential
resolution cause was not conclusively
established.

The incident must not be represented
as having a fully verified root cause.

### 4.4 Implemented Workaround

The provider configuration was adjusted
to use active environment credentials
rather than explicitly selecting the
named profile.

Temporary provisioning credentials were
exported through the AWS CLI.

```bash
eval "$(aws configure export-credentials \
  --profile ccm-provisioner \
  --format env)"
```

The active AWS identity was verified
before continuing.

```bash
aws sts get-caller-identity
```

Terraform initialization, planning,
and deployment subsequently succeeded.

Permanent credentials were not introduced.

### 4.5 Credential Expiration

Exported temporary credentials have a
limited lifetime.

A later infrastructure planning operation
encountered an expired token.

The expired environment credentials
were cleared.

The authorized AWS login was refreshed.

A new provisioning session was exported
and its identity verified.

The intended Terraform operation then
completed successfully.

### 4.6 Residual Limitations

The implemented workaround requires
operators to manage temporary credential
expiration.

The original aws_profile Terraform variable
was no longer consumed by the provider.

It was subsequently removed during the final
infrastructure security review.

A live Terraform plan returned exit code 0,
confirming no infrastructure changes were required.

The underlying provider credential
resolution behavior has not been
conclusively diagnosed.

### 4.7 Corrective Actions

| Action | Status |
|---|---|
| Verify local and assumed AWS identities | Verified |
| Use temporary environment credentials | Implemented |
| Document credential refresh procedure | Implemented |
| Avoid permanent credential workaround | Verified |
| Remove unused profile variable | Implemented and verified |
| Investigate direct provider authentication compatibility | Proposed |

Operational status: Deployment functional.

Root cause status: Not conclusively established.

---

## 5. Incident Management Principles

The implementation follows these principles:

- Distinguish observed facts from assumptions.
- Identify the affected trust boundary.
- Preserve existing security restrictions.
- Avoid unnecessary privilege expansion.
- Obtain authorization for sensitive changes.
- Verify recovery through end-to-end execution.
- Independently verify resulting evidence.
- Remove temporary permissions.
- Document unresolved technical limitations.

## 6. Supporting Records

Relevant implementation and validation records
include:

- Terraform configuration history.
- GitHub Actions execution history.
- Sanitized assessment summaries.
- Independent evidence verification results.
- IAM administrative configuration reviews.
- Controlled remediation records.

Supporting documentation:

- architecture.md
- security.md
- deployment.md
- operations.md
- remediation.md

Raw credentials, identity tokens, sensitive
infrastructure identifiers, and unreviewed
assessment evidence must not be published.

Incident records should be updated when
additional verified findings or corrective
actions become available.
