# Continuous Control Monitoring — Operations Runbook

## 1. Purpose

This runbook defines the operational procedures for
maintaining, monitoring, troubleshooting, and recovering
the AWS Continuous Control Monitoring system.

It supports routine engineering operations and provides
guidance for responding to security findings,
authentication failures, infrastructure drift,
and evidence collection problems.

## 2. Operational Scope

| Component | Operational Responsibility |
|---|---|
| AWS IAM | Identity and authorization |
| Terraform | Infrastructure configuration |
| GitHub Actions | Automated execution |
| Python monitoring engine | Security control evaluation |
| Amazon S3 | Evidence storage |
| AWS CloudTrail | Management activity logging |
| Historical reporting | Evidence verification and analysis |

The system operates within an authorized AWS lab.

It is not a production service with a contractual
availability commitment or formal service-level agreement.

## 3. Operational Responsibilities

| Identity | Responsibility |
|---|---|
| Account administrator | Administrative authorization and account-level changes |
| Local engineering identity | Development and authorized evidence retrieval |
| CCM-Provisioner | Infrastructure deployment and remediation |
| CCM-Monitor | Automated assessment and evidence upload |

The monitoring identity must not be used to
perform infrastructure remediation.

The lab uses distinct identities controlled by
one human operator.

Independent organizational separation of duties
is not implemented.

## 4. Monitoring Schedule

| Attribute | Configuration |
|---|---|
| Frequency | Daily |
| Schedule | 17 13 * * * |
| Time zone | UTC |
| Expected execution | 13:17 UTC |
| Manual execution | Supported |
| Unique controls | 10 |
| Evaluations per assessment | 18 |
| Required observation period | Minimum 14 days |

GitHub Actions schedules are not guaranteed
to execute at the exact configured time.

Delayed or missing executions must be investigated.

A missing assessment is not evidence of
successful control operation.

## 5. Operational Health Indicators

| Indicator | Expected State |
|---|---|
| Automated tests | All passing |
| GitHub Actions workflow | Successful execution |
| AWS authentication | Expected account and monitoring role |
| Unique controls | 10 |
| Resource evaluations | 18 |
| Evaluation errors | 0 |
| Evidence upload | Confirmed |
| Evidence checksum | Verified |
| Terraform drift | No unexpected changes |
| CloudTrail logging | Active |
| Scheduled assessment | Present for expected observation day |

A healthy monitoring system can identify
security control failures.

System health and security control health
must be evaluated separately.

## 6. Daily Operational Review

Review the following:

- Scheduled workflow execution occurred.
- Automated regression tests passed.
- AWS authentication succeeded.
- Expected controls were evaluated.
- Evaluation errors are absent.
- Security findings are reviewed.
- Evidence upload is confirmed.
- No unexpected assessment gaps exist.

From the repository root:

```bash
gh run list \
  --workflow aws-continuous-control-monitoring.yml \
  --limit 10
```

Inspect a specific workflow execution:

```bash
gh run view RUN_ID
```

Open the execution in GitHub:

```bash
gh run view RUN_ID --web
```

Replace RUN_ID with the relevant GitHub
Actions workflow execution identifier.

Review the sanitized assessment summary
and execution outcome.

## 7. Assessment Outcome Interpretation

| Outcome | Interpretation | Response |
|---|---|---|
| PASS | Configuration meets the defined baseline | Record and continue |
| FAIL | Configuration violates the defined baseline | Investigate and remediate |
| ERROR | Assessment could not be completed reliably | Investigate execution reliability |
| N/A | Control is not applicable | Review applicability |

The application uses the following exit codes:

| Exit Code | Meaning |
|---|---|
| 0 | Assessment completed without findings or errors |
| 1 | Assessment completed with security findings |
| 2 | Operational or evaluation error |

The workflow treats exit code 1 as a completed
assessment with security findings.

Exit code 2 produces an unsuccessful execution.

A successful GitHub Actions workflow must not
be interpreted as proof that every control passed.

## 8. Manual Assessment Execution

Manual execution is appropriate for:

- Initial deployment validation.
- Authorized remediation verification.
- Troubleshooting.
- Controlled configuration drift exercises.
- Recovery from a missed scheduled execution.

From the repository root:

```bash
gh workflow run \
  aws-continuous-control-monitoring.yml \
  --ref main
```

Review the resulting execution and assessment
summary through GitHub.

Manual assessments must remain distinguishable
from scheduled assessments.

Manual execution does not replace the requirement
to verify scheduled monitoring reliability.

## 9. Scheduled Observation Tracking

Retrieve scheduled workflow execution history:

```bash
gh run list \
  --workflow aws-continuous-control-monitoring.yml \
  --event schedule \
  --limit 100 \
  --json databaseId,createdAt,startedAt,updatedAt,conclusion,event
```

For each expected observation day, record:

- Expected execution date.
- GitHub workflow execution identifier.
- Actual execution time.
- Workflow conclusion.
- Assessment identifier.
- Evidence upload confirmation.
- Evidence integrity verification status.
- Control findings.
- Evaluation errors.

Correlate workflow assessment summaries with
the corresponding S3 evidence records.

The current evidence schema does not independently
record GitHub workflow execution provenance.

Scheduled execution history must therefore be
reconciled separately.

Do not count manual executions as scheduled
observation days.

Do not fabricate missing historical results.

## 10. Evidence Verification

Evidence verification must use an authorized
identity separate from the monitoring role.

Clear exported provisioning credentials:

```bash
unset AWS_ACCESS_KEY_ID
unset AWS_SECRET_ACCESS_KEY
unset AWS_SESSION_TOKEN
unset AWS_CREDENTIAL_EXPIRATION
```

Verify the intended identity:

```bash
aws sts get-caller-identity --profile default
```

Confirm the returned account and identity
before retrieving evidence.

From the project directory, generate verified
historical reports:

```bash
python -m src.history_main \
  --bucket "$CCM_EVIDENCE_BUCKET" \
  --profile default \
  --region us-east-1 \
  --output-dir reports/local
```

The CCM_EVIDENCE_BUCKET environment variable
must contain the authorized evidence bucket name.

See deployment.md for environment configuration.

The historical reporting process validates:

- Object retrieval.
- Object version identifiers.
- Object encryption configuration.
- Content length.
- SHA-256 object metadata.
- S3 object checksum.
- Assessment identifier.
- Assessment structure.
- Control inventory.
- Evaluation counts.
- Historical assessment ordering.

Generated reports:

- reports/local/history.md
- reports/local/history.csv

Historical reports must be reviewed before
publication.

Raw assessment evidence must not be committed
to source control.

## 11. Historical Reporting Limitations

Historical reporting processes available
assessment objects.

It does not independently establish:

- Completeness of scheduled monitoring.
- Authenticity of the assessment producer.
- Truthfulness of observed configuration evidence.
- Completeness of deleted object history.
- Independent organizational approval.
- Full schema validation of every evidence field.

Valid checksums do not prove that the
assessment contents are factually correct.

## 12. Security Finding Response

When a control reports FAIL:

1. Identify the affected control.
2. Identify the affected resource.
3. Review the expected configuration.
4. Review the observed configuration.
5. Confirm that the finding is reproducible.
6. Determine operational impact.
7. Identify the authorized remediation owner.
8. Obtain required change authorization.
9. Apply the approved remediation.
10. Execute a new assessment.
11. Independently verify the resulting evidence.
12. Document the outcome.

The monitoring role must not be granted
remediation permissions as a shortcut.

A finding remains open until recovery has
been validated.

## 13. Configuration Drift Management

Terraform-managed infrastructure must be
reconciled through the authorized provisioning
identity.

Verify the active identity before planning.

From the project Terraform directory:

```bash
terraform plan
```

Review any proposed changes.

For authorized remediation, generate a saved plan:

```bash
terraform plan -out=remediation.tfplan
```

Inspect the saved plan:

```bash
terraform show remediation.tfplan
```

Confirm that the proposed changes match the
approved remediation scope.

Apply only after authorization:

```bash
terraform apply remediation.tfplan
```

Verify the resulting resource configuration.

Run a new monitoring assessment.

Confirm that the affected control passes.

Run Terraform planning again to verify
that no unexpected changes remain.

Terraform reconciliation does not replace
independent security assessment.

## 14. Account-Level Findings

The following settings are intentionally
managed outside project Terraform:

- IAM password policy.
- Regional EBS encryption by default.

These settings may affect resources and
identities outside the project.

Account-level remediation requires
administrative authorization and impact review.

The provisioning and monitoring roles must
not receive unnecessary account-wide
configuration permissions.

See remediation.md for the original
authorized changes.

## 15. Troubleshooting — Authentication

### Expired Temporary Credentials

Symptoms:

- ExpiredToken.
- Failed Terraform authentication.
- Failed AWS API requests.

Response:

Clear expired environment credentials.

```bash
unset AWS_ACCESS_KEY_ID
unset AWS_SECRET_ACCESS_KEY
unset AWS_SESSION_TOKEN
unset AWS_CREDENTIAL_EXPIRATION
```

Refresh the authorized login.

```bash
aws login --profile default
```

Verify the local engineering identity.

```bash
aws sts get-caller-identity --profile default
```

Verify provisioning role assumption.

```bash
aws sts get-caller-identity \
  --profile ccm-provisioner
```

Export fresh temporary credentials when
required for Terraform.

```bash
eval "$(aws configure export-credentials \
  --profile ccm-provisioner \
  --format env)"
```

Verify the active session.

```bash
aws sts get-caller-identity
```

Retry only the intended authorized operation.

Do not print exported credential values.

### GitHub OIDC Authentication Failure

Symptoms:

- AssumeRoleWithWebIdentity authorization failure.
- Monitoring job fails before AWS assessment.

Investigate:

- OIDC provider configuration.
- Token audience.
- Repository identity.
- Immutable owner and repository identifiers.
- Authorized branch.
- Monitoring role trust policy.

Inspect the repository subject configuration:

```bash
gh api \
  repos/OWNER/REPOSITORY/actions/oidc/customization/sub
```

Replace OWNER and REPOSITORY with the
authorized repository values.

Do not print or publish raw OIDC tokens.

Do not weaken the trust policy to permit
unrestricted repository or branch access.

Obtain administrative authorization for
required trust policy changes.

See incidents.md for the original OIDC
authentication failure and recovery.

## 16. Troubleshooting — Authorization

Symptoms:

- AccessDenied.
- Failed AWS configuration discovery.
- Failed Terraform resource reconciliation.
- Failed evidence upload.

Response:

1. Identify the failed AWS API operation.
2. Verify the active AWS identity.
3. Verify the target resource.
4. Review the identity policy.
5. Review the permissions boundary.
6. Review applicable resource policies.
7. Review relevant policy conditions.
8. Determine whether the denial is expected.
9. Obtain authorization for necessary changes.

An expected authorization denial may demonstrate
that a security boundary is functioning correctly.

Do not attach unrestricted administrator
permissions to resolve an isolated API failure.

An authorization failure during assessment
must not be classified as a passing control.

## 17. Troubleshooting — Automated Tests

Symptoms:

- Failed regression tests.
- Monitoring job does not execute.
- Dependency installation failure.

From the project directory:

```bash
python -m pip check
python -m pytest -q
```

For additional failure details:

```bash
python -m pytest -x -vv
```

Investigate the failed test and its associated
application behavior.

Review dependency changes and recent commits.

Do not disable failing tests merely to
allow monitoring execution.

Changes to control logic must be followed
by regression testing and authorized deployment.

## 18. Troubleshooting — Evidence Upload

Symptoms:

- Missing evidence confirmation.
- S3 authorization failure.
- Checksum mismatch.
- Conditional write failure.

Investigate:

- Active monitoring role.
- Evidence bucket identity.
- Authorized runs prefix.
- Monitoring permissions boundary.
- Bucket policy.
- Encryption configuration.
- Evidence checksum calculation.
- Existing object key conflicts.

Do not overwrite an existing assessment
to conceal an upload failure.

Do not manually fabricate replacement
evidence.

If upload success cannot be established,
record the execution as incomplete.

Perform a new authorized assessment
after resolving the underlying problem.

## 19. Troubleshooting — Evidence Integrity

Symptoms:

- SHA-256 verification failure.
- Unexpected object length.
- Missing object checksum.
- Unexpected assessment identifier.
- Invalid historical assessment structure.

Response:

1. Stop processing the affected evidence.
2. Preserve the original object version.
3. Record the affected assessment identifier.
4. Verify the retrieval identity.
5. Review object metadata and version information.
6. Investigate the collection and retrieval process.
7. Determine whether corruption or unauthorized
   modification may have occurred.
8. Escalate to the authorized administrator.

Do not modify the original evidence or
recalculate its checksum to conceal a mismatch.

A checksum mismatch is an evidence reliability
problem, not automatically proof of malicious activity.

## 20. Troubleshooting — Missed Scheduled Execution

Symptoms:

- No scheduled workflow execution.
- Missing expected assessment evidence.
- Unexpected observation gap.

Investigate:

- Workflow enabled status.
- Default branch configuration.
- Schedule configuration.
- GitHub Actions usage availability.
- Repository activity requirements.
- GitHub service availability.
- Workflow concurrency.
- Recent workflow configuration changes.

Inspect workflow status:

```bash
gh workflow list
```

Inspect scheduled execution history:

```bash
gh run list \
  --workflow aws-continuous-control-monitoring.yml \
  --event schedule \
  --limit 30
```

Trigger a manual assessment if authorized
and operationally necessary.

Record the missed scheduled execution
separately.

A manual recovery assessment does not
retroactively eliminate the observation gap.

Extend the observation period if necessary
to satisfy project acceptance requirements.

## 21. CloudTrail Operational Review

Verify the designated trail status.

```bash
aws cloudtrail get-trail-status \
  --name "$CCM_CLOUDTRAIL_NAME" \
  --region us-east-1 \
  --profile ccm-provisioner
```

Review:

- IsLogging.
- LatestDeliveryTime.
- LatestDeliveryError.
- LatestDigestDeliveryTime.
- LatestDigestDeliveryError.

Confirm that logging is active and
investigate unexpected delivery errors.

The local evidence retrieval identity
may inspect authorized log storage.

CloudTrail configuration checks and
delivery status do not establish complete
log integrity or event coverage.

Full cryptographic digest-chain validation
is outside the implemented operational scope.

## 22. Weekly Operational Review

Perform a periodic review of:

- Scheduled execution history.
- Historical control pass rates.
- Recurring control failures.
- Evaluation errors.
- Evidence verification results.
- Terraform configuration drift.
- CloudTrail delivery status.
- AWS expenditure.
- GitHub Actions usage.
- Credential and permission changes.

Historical trends should inform
engineering priorities.

Repeated findings should be investigated
for systemic causes rather than treated
only as isolated events.

## 23. Cost Management

Review AWS billing and available credits.

Review GitHub Actions included usage
and configured spending controls.

Investigate unexpected expenditure,
including storage growth and logging volume.

The project uses lifecycle policies to
limit retained evidence and log storage.

AWS budget notifications do not necessarily
prevent expenditure.

Budget email verification remains an
outstanding operational item.

Do not authorize account upgrades or
additional billable infrastructure without
administrative approval.

## 24. Change Management

Every sensitive configuration change
should record:

- Change identifier.
- Business or technical justification.
- Affected resources.
- Expected impact.
- Required authorization.
- Implementation procedure.
- Recovery procedure.
- Validation evidence.
- Final outcome.

The original implementation includes:

| Change | Description |
|---|---|
| CHG-001 | IAM password policy remediation |
| CHG-002 | Regional EBS encryption remediation |
| CHG-003 | Controlled S3 versioning failure and recovery |

See remediation.md for detailed records.

Temporary elevated permissions must be
removed after the authorized operation.

## 25. Operational Escalation

The following response priorities are
proposed for the lab.

| Priority | Condition | Response |
|---|---|---|
| P1 | Suspected identity compromise or evidence manipulation | Suspend affected execution and escalate immediately |
| P2 | Authentication failure or evidence collection unavailable | Investigate promptly |
| P3 | Confirmed security configuration finding | Review impact and authorize remediation |
| P4 | Documentation or noncritical reporting issue | Schedule correction |

Actual severity depends on business impact,
resource sensitivity, and operational context.

These priorities are not contractual
incident response service levels.

## 26. Emergency Containment

If compromise of the monitoring system
is suspected:

1. Preserve available evidence.
2. Identify the affected execution or identity.
3. Escalate to the authorized administrator.
4. Suspend affected workflow execution if authorized.
5. Review active role sessions and trust relationships.
6. Investigate repository and workflow changes.
7. Review available CloudTrail records.
8. Revoke or restrict compromised access as appropriate.
9. Restore trusted configuration.
10. Validate recovery before resuming monitoring.

Workflow disablement does not automatically
invalidate existing AWS role sessions.

Session containment requires separate
AWS authorization and investigation.

Emergency containment procedures have not
been exercised in the original lab.

## 27. Operational Maintenance

Before updating application dependencies:

- Review the proposed version changes.
- Review compatibility and security implications.
- Update dependencies in a controlled change.
- Execute regression tests.
- Validate workflow execution.
- Verify evidence collection.

Before updating Terraform providers:

- Review provider release information.
- Review dependency lock file changes.
- Validate Terraform configuration.
- Review the proposed execution plan.
- Obtain authorization before applying changes.

Do not combine unrelated infrastructure
and application changes unnecessarily.

## 28. Infrastructure Retirement

Infrastructure retirement requires
explicit administrative authorization.

The retirement plan should address:

- Scheduled workflow disablement.
- Evidence retention obligations.
- Required evidence export.
- Monitoring trust revocation.
- Temporary credential cleanup.
- CloudTrail retention requirements.
- Versioned S3 object management.
- Terraform-managed resource removal.
- Administrative bootstrap cleanup.
- Final billing review.

The original provisioning role does not
have unrestricted deletion permissions.

Automated teardown has not been implemented
or validated.

Do not execute an unreviewed destructive
operation against the environment.

## 29. Operational Acceptance Status

| Capability | Status |
|---|---|
| Manual monitoring execution | Verified |
| Federated authentication | Verified |
| Automated regression testing | Verified |
| Security finding detection | Verified |
| Authorized remediation | Verified |
| Terraform drift recovery | Verified |
| Independent evidence verification | Verified |
| Historical reporting | Verified |
| Daily schedule configuration | Implemented |
| Successful scheduled execution | 15 assessments verified |
| Fourteen-day scheduled observation | Concluded; 13 of 14 local dates covered |
| Independent missed-run alerting | Not implemented |
| Emergency containment exercise | Not performed |
| Automated infrastructure retirement | Not implemented |

Status reflects operational validation reviewed
on December 29, 2026.

The original observation window concluded on December 27,
with supplemental monitoring on December 28.

See the [final assessment report](../reports/final-assessment.md)
for verified results and scheduling limitations.

## 30. Supporting Documentation

- architecture.md — Implemented system design.
- requirements.md — Requirements and acceptance criteria.
- control-mapping.md — Security control definitions.
- security.md — Threat model and security architecture.
- deployment.md — Deployment and administrative bootstrap.
- incidents.md — Authentication incident record.
- remediation.md — Authorized remediation records.

This runbook should evolve alongside the
infrastructure, monitoring application,
and operational requirements.
