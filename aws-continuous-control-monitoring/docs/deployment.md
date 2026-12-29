# Continuous Control Monitoring — Deployment Guide

## 1. Purpose

This guide describes the prerequisites, administrative
bootstrap, infrastructure deployment, application setup,
and validation procedures for the AWS Continuous Control
Monitoring system.

The original implementation was successfully deployed
and validated in an authorized AWS lab.

Independent reproduction in a separate AWS account
has not yet been tested.

## 2. Deployment Architecture

Deployment consists of five stages:

1. Prepare the local engineering environment.
2. Establish administrative IAM prerequisites.
3. Deploy infrastructure through Terraform.
4. Configure GitHub Actions and federated authentication.
5. Validate monitoring execution and evidence collection.

Administrative bootstrap is intentionally separated
from routine infrastructure provisioning.

## 3. Prerequisites

### Local Engineering Tools

| Tool | Requirement | Validated Version |
|---|---|---|
| Python | Python 3.14 | 3.14.10 |
| Terraform | >= 1.10, < 2.0 | 1.17.2 |
| AWS provider | 6.x | 6.75.0 |
| AWS CLI | Version 2 with login support | 2.42.1 |
| Git | Version control | 2.54.0 |
| GitHub CLI | Authenticated repository access | 2.105.0 |
| VS Code | Recommended editor | 1.150.0 |
| actionlint | Workflow validation | 1.7.12 |
| shellcheck | Shell script validation | 0.12.0 |

The original local deployment environment used
macOS on Apple Silicon.

Automated workflow execution uses GitHub-hosted
Ubuntu runners.

### AWS Prerequisites

- An authorized AWS account.
- An authorized account administrator.
- Root MFA enabled.
- No permanent root access keys.
- A local engineering identity.
- Temporary AWS authentication capability.
- Access to the intended AWS region.
- Billing visibility and expenditure authorization.

### GitHub Prerequisites

- A GitHub account.
- A repository containing the project.
- Administrative access to repository settings.
- GitHub Actions enabled.
- Permission to configure repository secrets.
- Permission to configure repository variables.
- A main branch containing the workflow definition.

## 4. Cost and Authorization Review

Before deployment, review:

- AWS account plan and service eligibility.
- Available credits and expiration dates.
- AWS billing configuration.
- GitHub Actions included usage.
- GitHub Actions spending controls.
- Expected evidence storage volume.
- Expected CloudTrail storage volume.

The architecture does not require:

- EC2 instances.
- NAT gateways.
- Managed databases.
- Customer-managed KMS keys.
- Dedicated dashboard hosting.

AWS storage, requests, logging, and GitHub Actions
execution may incur charges depending on account
eligibility and usage.

Do not assume that the architecture is universally free.

Budget alerts provide expenditure visibility but
do not necessarily prevent spending.

Do not upgrade an account plan or introduce additional
billable services without authorization.

## 5. Repository Preparation

Clone an authorized copy of the repository.

```bash
git clone YOUR_REPOSITORY_URL
cd job-driven-engineering
```

Enter the project directory.

```bash
cd aws-continuous-control-monitoring
```

The repository URL must be replaced with the
appropriate deployment repository.

The original repository was maintained privately
during development and security validation.

## 6. Python Environment

Create an isolated Python environment.

```bash
python3.14 -m venv .venv
source .venv/bin/activate
```

Install the pinned dependencies.

```bash
python -m pip install -r requirements.txt
python -m pip check
```

Run the automated regression tests.

```bash
python -m pytest -q
```

The validated implementation contains 225
passing automated test cases.

The dependency file includes Boto3, Botocore,
Pytest, AWS CRT, and supporting dependencies.

AWS CRT supports the local AWS authentication
mechanism used during the original implementation.

Pinned dependency versions improve reproducibility
but do not independently establish package integrity
or absence of vulnerabilities.

## 7. Administrative Bootstrap

### Required Authority

This stage requires an authorized AWS administrator.

Routine engineering and monitoring identities
should not receive unrestricted administrative
permissions to perform bootstrap activities.

The original implementation used the account
administrator to establish narrowly delegated
engineering permissions.

### Required IAM Components

| Component | Purpose |
|---|---|
| Local engineering identity | Temporary local AWS authentication |
| CCM-Provisioner | Authorized infrastructure deployment |
| CCM-MonitorBoundary | Maximum delegated monitoring permissions |
| CCM-Monitor | Automated monitoring execution |

The provisioning role and monitoring permissions
boundary are administrative prerequisites.

The monitoring role is subsequently created
through Terraform.

### Resource Naming

The original deployment uses:

| Setting | Value |
|---|---|
| Project name | aws-ccm |
| Environment | lab |
| AWS region | us-east-1 |
| Provisioning role | CCM-Provisioner |
| Monitoring role | CCM-Monitor |
| Monitoring boundary | CCM-MonitorBoundary |

Project bucket names follow these patterns:

- aws-ccm-lab-evidence-ACCOUNT_ID
- aws-ccm-lab-test-ACCOUNT_ID
- aws-ccm-lab-cloudtrail-ACCOUNT_ID

The designated CloudTrail trail is:

- aws-ccm-lab-trail

ACCOUNT_ID represents the deployment account
identifier rather than a literal string.

Administrative IAM policies must be aligned with
the selected project names, account, and region.

Changing Terraform variables without updating
the administrative policy scopes may cause
authorization failures.

## 8. Provisioning Role

Create the CCM-Provisioner role through an
authorized administrative process.

Its trust relationship must permit assumption
by the designated local engineering identity.

An illustrative trust policy is:

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Principal": {
        "AWS": "arn:aws:iam::ACCOUNT_ID:user/ENGINEERING_USER"
      },
      "Action": "sts:AssumeRole"
    }
  ]
}
```

Replace ACCOUNT_ID and ENGINEERING_USER with
the authorized deployment values.

This example reflects the original lab identity
model and is not a universal production trust policy.

Production implementations should consider centralized
federated access, stronger authentication conditions,
and independently governed role assignment.

### Discovery Permissions

The original provisioning role uses a policy
named CCM-DiscoveryPolicy.

Its discovery capabilities include:

| Service | Required Discovery Operations |
|---|---|
| IAM | GetAccountSummary |
| IAM | GetAccountPasswordPolicy |
| IAM | ListOpenIDConnectProviders |
| IAM | GetOpenIDConnectProvider |
| S3 | ListAllMyBuckets |
| CloudTrail | DescribeTrails |
| CloudTrail | GetTrailStatus |
| CloudTrail | GetEventSelectors |
| EC2 | GetEbsEncryptionByDefault |
| EC2 | DescribeSecurityGroups |
| EC2 | DescribeSecurityGroupRules |

Regional EC2 discovery permissions are restricted
to the approved deployment region.

Some discovery APIs require wildcard resource scope.

Wildcard resource scope must not be confused with
unrestricted service permissions.

### Infrastructure Provisioning Permissions

The original provisioning role uses a separate
policy named CCM-ProvisioningPolicy.

The policy authorizes operations required to
deploy and maintain the project infrastructure.

| Resource | Authorized Capability |
|---|---|
| Three project buckets | Creation and configuration |
| Designated CloudTrail trail | Creation and logging configuration |
| GitHub OIDC provider | Creation and required inspection |
| CCM-Monitor | Creation with required permissions boundary |
| CCM-Monitor inline policy | Configuration and inspection |

S3 provisioning operations include:

- CreateBucket.
- ListBucket.
- GetBucketLocation.
- GetBucketAcl.
- GetBucketTagging.
- PutBucketTagging.
- GetBucketPolicy.
- PutBucketPolicy.
- GetBucketPolicyStatus.
- GetBucketPublicAccessBlock.
- PutBucketPublicAccessBlock.
- GetBucketOwnershipControls.
- PutBucketOwnershipControls.
- GetEncryptionConfiguration.
- PutEncryptionConfiguration.
- GetBucketVersioning.
- PutBucketVersioning.
- GetLifecycleConfiguration.
- PutLifecycleConfiguration.

Additional read-only S3 configuration operations
support Terraform provider state reconciliation:

- GetBucketCORS.
- GetBucketWebsite.
- GetBucketLogging.
- GetBucketObjectLockConfiguration.
- GetBucketRequestPayment.
- GetReplicationConfiguration.
- GetAccelerateConfiguration.

CloudTrail provisioning operations include:

- CreateTrail.
- GetTrail.
- StartLogging.
- PutEventSelectors.
- GetTrailStatus.
- GetEventSelectors.
- AddTags.
- ListTags.

IAM provisioning operations include:

- CreateOpenIDConnectProvider.
- GetOpenIDConnectProvider.
- TagOpenIDConnectProvider.
- ListOpenIDConnectProviderTags.
- CreateRole.
- GetRole.
- TagRole.
- ListRoleTags.
- PutRolePolicy.
- GetRolePolicy.
- ListRolePolicies.
- ListAttachedRolePolicies.

These operations must be scoped to the intended
project resources wherever supported.

The CreateRole authorization must require the
designated monitoring permissions boundary.

The provisioning role must not receive permission
to modify its own authorization policies.

Routine provisioning does not require unrestricted
IAM administration or iam:PassRole.

This inventory documents the original bootstrap
permissions rather than providing a directly
deployable administrative policy template.

Administrative policies must be reviewed and
constructed for the target account.

## 9. Monitoring Permissions Boundary

Create the customer-managed IAM policy:

CCM-MonitorBoundary

The permissions boundary must exist before
Terraform creates CCM-Monitor.

The boundary limits delegated monitoring permissions
to the approved assessment and evidence operations.

### Account Discovery

Allow:

- iam:GetAccountSummary.
- iam:GetAccountPasswordPolicy.

These operations require account-level resource scope.

### CloudTrail Discovery

Allow:

- cloudtrail:DescribeTrails.
- cloudtrail:GetTrailStatus.
- cloudtrail:GetEventSelectors.

Restrict resource-specific operations to the
designated CloudTrail trail.

### Regional EC2 Discovery

Allow:

- ec2:GetEbsEncryptionByDefault.
- ec2:DescribeSecurityGroups.
- ec2:DescribeSecurityGroupRules.

Restrict these operations to the approved region
using the appropriate AWS condition.

### S3 Configuration Discovery

Allow:

- s3:GetBucketPublicAccessBlock.
- s3:GetEncryptionConfiguration.
- s3:GetBucketVersioning.
- s3:GetBucketPolicy.
- s3:GetBucketLocation.

Restrict these operations to the three project
buckets.

### Evidence Upload

Allow:

- s3:PutObject.

Restrict the resource to:

arn:aws:s3:::EVIDENCE_BUCKET/runs/*

The boundary must not grant unnecessary remediation,
object deletion, or administrative capabilities.

The monitoring identity policy and permissions
boundary should be reviewed together.

A permissions boundary does not grant permissions
by itself.

## 10. Local AWS Authentication

Authenticate using the authorized engineering identity.

```bash
aws login --profile default
```

Verify the active identity.

```bash
aws sts get-caller-identity --profile default
```

Configure a named profile for the provisioning role.

```bash
aws configure set role_arn \
  arn:aws:iam::ACCOUNT_ID:role/CCM-Provisioner \
  --profile ccm-provisioner

aws configure set source_profile default \
  --profile ccm-provisioner

aws configure set region us-east-1 \
  --profile ccm-provisioner

aws configure set output json \
  --profile ccm-provisioner
```

Replace ACCOUNT_ID with the authorized AWS
account identifier.

Verify role assumption.

```bash
aws sts get-caller-identity \
  --profile ccm-provisioner
```

The returned identity must represent an assumed
session of CCM-Provisioner in the intended account.

Do not continue if the returned account or
role is unexpected.

Do not use permanent AWS access keys as a
workaround for authentication problems.

## 11. Terraform Authentication

The original implementation encountered an AWS
provider credential resolution issue when using
the named role profile directly.

AWS CLI role assumption remained functional.

The implemented workaround exports temporary
credentials from the authorized provisioning profile.

```bash
eval "$(aws configure export-credentials \
  --profile ccm-provisioner \
  --format env)"
```

Verify the active session.

```bash
aws sts get-caller-identity
```

The Terraform provider uses the active environment
credentials.

Do not print, publish, or commit exported credentials.

Temporary credentials expire.

If the session expires, refresh the authorized
AWS login and provisioning session.

The exact underlying provider credential resolution
failure was not conclusively established.

## 12. Terraform Configuration

Enter the Terraform directory.

```bash
cd terraform
```

The infrastructure is organized into:

| File | Responsibility |
|---|---|
| versions.tf | Terraform and provider constraints |
| providers.tf | AWS provider configuration |
| variables.tf | Deployment parameters |
| locals.tf | Naming and shared configuration |
| s3.tf | Storage infrastructure |
| cloudtrail.tf | AWS activity logging |
| iam.tf | Federated monitoring identity |
| outputs.tf | Deployment outputs |

The provider dependency lock file must remain
under version control.

Terraform state, saved plans, and environment-specific
variable files must remain excluded from public
source control.

## 13. Deployment Variables

The implementation exposes the following
configuration parameters:

| Variable | Purpose |
|---|---|
| aws_region | Primary assessment region |
| project_name | Project resource naming |
| environment | Environment identifier |
| github_repository | GitHub owner and repository |
| github_branch | Authorized branch |
| github_owner_id | Immutable GitHub owner identifier |
| github_repository_id | Immutable GitHub repository identifier |
| evidence_retention_days | Evidence retention period |

The AWS provider consumes temporary credentials
from the local execution environment.

The unused profile variable was removed during
the final infrastructure security review.

### GitHub Identity Discovery

Use the GitHub CLI to inspect the deployment
repository identity.

```bash
gh api repos/OWNER/REPOSITORY \
  --jq '{repository: .full_name, owner_id: .owner.id, repository_id: .id}'
```

Inspect the repository OIDC subject configuration.

```bash
gh api \
  repos/OWNER/REPOSITORY/actions/oidc/customization/sub
```

Replace OWNER and REPOSITORY with the intended
deployment repository.

The original implementation uses immutable
GitHub OIDC subject identifiers.

The configured subject must match the actual
repository identity claim format.

### Environment-Specific Variables

Create an ignored terraform.tfvars file containing
the appropriate deployment values.

Illustrative configuration:

```hcl
aws_region              = "us-east-1"
project_name            = "aws-ccm"
environment             = "lab"
github_repository       = "OWNER/REPOSITORY"
github_branch           = "main"
github_owner_id         = "OWNER_ID"
github_repository_id    = "REPOSITORY_ID"
evidence_retention_days = 90
```

Replace all identity placeholders before deployment.

The GitHub repository, owner ID, and repository ID
are required configuration inputs without defaults.

Each deployment must explicitly configure its own
authorized GitHub repository identity.

Repository identity inputs reject null values and
validate repository and numeric ID formats.

Repository identity identifiers are not authentication
credentials, but deployment-specific configuration
should remain explicit.

## 14. Terraform Deployment

### Local Operational Data Protection

Run `umask 077` before creating Terraform state,
variable files, or saved plans.

Existing state, backup, variable, and plan files
should have permissions of 600.

Verify permissions after Terraform operations.

These files must remain excluded from Git.
Restrictive permissions do not provide encryption
or protection against privileged local access.

Production deployments should use a secured remote
state backend with access controls, encryption,
locking, and auditability.

### Infrastructure Initialization

Initialize the Terraform working directory.

```bash
terraform init
```

Check formatting and configuration validity.

```bash
terraform fmt -check
terraform validate
```

Generate a saved execution plan.

```bash
terraform plan -out=deployment.tfplan
```

Review the proposed infrastructure changes.

```bash
terraform show deployment.tfplan
```

Before applying, confirm:

- The intended AWS account is active.
- The intended region is configured.
- Resource names match administrative IAM policies.
- The monitoring role uses the required boundary.
- OIDC trust matches the intended repository.
- No unexpected destructive changes are proposed.
- No unauthorized billable services are introduced.

Apply only an authorized and reviewed plan.

```bash
terraform apply deployment.tfplan
```

Inspect the deployed resource inventory.

```bash
terraform state list
```

The original deployment contains 24 managed
Terraform resources.

Verify configuration reconciliation.

```bash
terraform plan
```

A successful initial deployment should produce
no unexpected subsequent changes.

Do not apply a plan containing unexpected changes
without investigation and authorization.

## 15. Infrastructure Outputs

The Terraform configuration provides:

| Output | Purpose |
|---|---|
| aws_region | Assessment region |
| evidence_bucket_name | Assessment evidence storage |
| test_bucket_name | Controlled failure resource |
| cloudtrail_bucket_name | AWS activity log storage |
| monitored_buckets | Project bucket inventory |
| cloudtrail_name | Designated CloudTrail trail |
| monitoring_role_arn | Federated monitoring identity |
| github_oidc_provider_arn | Configured identity provider |

Inspect deployment outputs locally.

```bash
terraform output
```

Outputs may contain deployment-specific
infrastructure identifiers.

Do not publish unreviewed output or Terraform state.

## 16. GitHub Actions Configuration

### Repository Secrets

Configure the following repository secrets:

| Secret | Source |
|---|---|
| AWS_ACCOUNT_ID | Authorized deployment account |
| AWS_ROLE_ARN | monitoring_role_arn |
| CCM_EVIDENCE_BUCKET | evidence_bucket_name |
| CCM_TEST_BUCKET | test_bucket_name |
| CCM_CLOUDTRAIL_BUCKET | cloudtrail_bucket_name |
| CCM_CLOUDTRAIL_NAME | cloudtrail_name |

These values identify deployment infrastructure.

They are not permanent AWS authentication credentials.

Do not configure AWS_ACCESS_KEY_ID or
AWS_SECRET_ACCESS_KEY for this workflow.

### Repository Variables

Configure:

| Variable | Value |
|---|---|
| AWS_REGION | us-east-1 |

Adjust the region if an alternative authorized
deployment region is used.

### Secret Configuration Example

From the Terraform directory:

```bash
terraform output -raw monitoring_role_arn \
  | gh secret set AWS_ROLE_ARN

terraform output -raw evidence_bucket_name \
  | gh secret set CCM_EVIDENCE_BUCKET

terraform output -raw test_bucket_name \
  | gh secret set CCM_TEST_BUCKET

terraform output -raw cloudtrail_bucket_name \
  | gh secret set CCM_CLOUDTRAIL_BUCKET

terraform output -raw cloudtrail_name \
  | gh secret set CCM_CLOUDTRAIL_NAME

terraform output -raw aws_region \
  | gh variable set AWS_REGION
```

Configure the account identifier through the
authorized provisioning profile.

```bash
aws sts get-caller-identity \
  --profile ccm-provisioner \
  --query Account \
  --output text \
  | gh secret set AWS_ACCOUNT_ID
```

Confirm the GitHub CLI is targeting the intended
repository before configuring any values.

### Repository Security Settings

The original deployment uses:

- GitHub Actions enabled.
- Restricted permitted action sources.
- Full commit SHA pinning.
- Read-only default workflow permissions.
- Fork workflow execution disabled.
- Cross-repository workflow access disabled.
- Restricted workflow approval capabilities.
- Configured workflow retention.

The permitted action sources include:

- actions/checkout.
- actions/setup-python.
- aws-actions/configure-aws-credentials.

Repository settings must be reviewed for the
deployment repository and GitHub account plan.

## 17. Workflow Deployment

The workflow is located at:

.github/workflows/aws-continuous-control-monitoring.yml

The workflow supports:

- Manual execution.
- Daily scheduled execution.
- Automated regression testing.
- Federated AWS authentication.
- Live control assessment.
- Evidence upload.
- Sanitized assessment summaries.

The configured daily schedule is:

```yaml
schedule:
  - cron: "17 13 * * *"
```

GitHub Actions schedules use UTC.

The configured execution time is 13:17 UTC.

Scheduled execution may be delayed or missed.

A configured schedule is not proof of successful
scheduled monitoring.

## 18. Workflow Validation

Return to the repository root.

Validate workflow syntax.

```bash
actionlint
```

Confirm that the intended workflow is available.

```bash
gh workflow list
```

Trigger an authorized manual assessment.

```bash
gh workflow run \
  aws-continuous-control-monitoring.yml \
  --ref main
```

Inspect recent executions.

```bash
gh run list \
  --workflow aws-continuous-control-monitoring.yml \
  --limit 5
```

Review the workflow execution through GitHub.

Successful validation requires:

- Automated tests pass.
- AWS federated authentication succeeds.
- The expected account identity is verified.
- The expected monitoring role is verified.
- Ten unique controls are evaluated.
- Eighteen resource evaluations are recorded.
- Assessment evidence is uploaded successfully.
- A sanitized assessment summary is generated.

A control finding does not automatically indicate
workflow execution failure.

Operational errors must remain distinguishable
from security configuration findings.

## 19. Local Monitoring Execution

Local assessment execution is useful for
development and troubleshooting.

From the project directory, configure the
required environment variables.

```bash
export AWS_REGION="$(terraform -chdir=terraform output -raw aws_region)"

export AWS_ACCOUNT_ID="$(aws sts get-caller-identity --query Account --output text)"

export CCM_EVIDENCE_BUCKET="$(terraform -chdir=terraform output -raw evidence_bucket_name)"

export CCM_TEST_BUCKET="$(terraform -chdir=terraform output -raw test_bucket_name)"

export CCM_CLOUDTRAIL_BUCKET="$(terraform -chdir=terraform output -raw cloudtrail_bucket_name)"

export CCM_CLOUDTRAIL_NAME="$(terraform -chdir=terraform output -raw cloudtrail_name)"
```

Execute a local assessment.

```bash
python -m src.main
```

The authorized provisioning identity supports
the configuration discovery operations.

The original provisioning role does not have
the monitoring evidence upload permission.

Do not expand provisioning permissions simply
to enable local evidence uploads.

The automated workflow is the intended
evidence upload execution path.

### Application Exit Codes

| Exit Code | Meaning |
|---|---|
| 0 | Assessment completed without findings or errors |
| 1 | Assessment completed with security findings |
| 2 | Operational or evaluation error |

Local raw evidence must remain excluded from
public source control.

## 20. Evidence Verification

Use a separate authorized evidence retrieval identity.

The original local engineering identity has
the required S3 read permissions.

Clear exported provisioning credentials before
using the separate identity.

```bash
unset AWS_ACCESS_KEY_ID
unset AWS_SECRET_ACCESS_KEY
unset AWS_SESSION_TOKEN
unset AWS_CREDENTIAL_EXPIRATION
```

Verify the intended evidence retrieval identity.

```bash
aws sts get-caller-identity --profile default
```

From the project directory, generate verified
historical reports.

```bash
python -m src.history_main \
  --bucket "$CCM_EVIDENCE_BUCKET" \
  --profile default \
  --region us-east-1 \
  --output-dir reports/local
```

The reporting process retrieves stored evidence,
verifies object integrity, validates assessment
structure, and generates historical summaries.

Generated reports include:

- reports/local/history.md
- reports/local/history.csv

The original local engineering identity retains
broader S3 permissions than necessary.

A production implementation should use a
dedicated evidence reader role.

## 21. Account-Level Configuration

The project evaluates two security settings that
are intentionally managed outside the project
Terraform lifecycle:

- IAM password policy.
- Regional EBS encryption by default.

These settings may affect resources and identities
outside the project.

Changes require separate administrative authorization
and impact review.

An initial assessment may identify these settings
as control failures.

Do not treat those findings as deployment errors.

Do not automatically modify account-wide settings
without approval.

See remediation.md for the original authorized
account configuration changes.

## 22. Deployment Acceptance Checklist

### Administrative Bootstrap

- [ ] Authorized deployment account confirmed.
- [ ] Cost and account eligibility reviewed.
- [ ] Local engineering identity configured.
- [ ] Provisioning role configured.
- [ ] Monitoring permissions boundary configured.
- [ ] Administrative policy scopes reviewed.

### Local Environment

- [ ] Required tools installed.
- [ ] Python environment created.
- [ ] Dependencies installed.
- [ ] Automated regression tests passed.
- [ ] Temporary AWS authentication verified.

### Infrastructure

- [ ] Deployment variables configured.
- [ ] GitHub identity claims verified.
- [ ] Terraform initialized.
- [ ] Terraform configuration validated.
- [ ] Deployment plan reviewed.
- [ ] Authorized deployment completed.
- [ ] Post-deployment reconciliation completed.

### Automation

- [ ] Repository secrets configured.
- [ ] Repository variables configured.
- [ ] Repository security settings reviewed.
- [ ] Workflow syntax validated.
- [ ] Manual workflow execution successful.
- [ ] Federated identity verified.
- [ ] Assessment evidence stored.

### Evidence and Operations

- [ ] Independent evidence retrieval successful.
- [ ] Evidence integrity verified.
- [ ] Historical reporting successful.
- [ ] CloudTrail delivery reviewed.
- [ ] Scheduled execution verified.
- [ ] Required observation period completed.

This checklist is intended for a new deployment.

It does not represent the historical completion
status of the original implementation.

## 23. Deployment Troubleshooting

### Expired AWS Credentials

Symptoms:

- ExpiredToken errors.
- Failed Terraform authentication.
- Failed AWS configuration discovery.

Response:

1. Clear expired exported credentials.
2. Refresh the authorized AWS login.
3. Verify the local identity.
4. Verify provisioning role assumption.
5. Export fresh temporary credentials.
6. Verify the active identity.
7. Retry the authorized operation.

### Terraform Authorization Failure

Symptoms:

- AccessDenied errors.
- Resource creation failure.
- Configuration reconciliation failure.

Response:

1. Identify the failed API operation.
2. Verify the active AWS identity.
3. Review the intended resource scope.
4. Compare the operation against authorized policies.
5. Obtain approval for any necessary permission change.
6. Retry after scoped remediation.

Do not attach unrestricted administrator permissions
as a troubleshooting shortcut.

### GitHub OIDC Authentication Failure

Symptoms:

- AssumeRoleWithWebIdentity authorization failure.
- Failure before monitoring execution.

Response:

1. Verify the configured OIDC provider.
2. Verify the expected token audience.
3. Inspect the repository subject configuration.
4. Verify immutable repository identifiers.
5. Verify the authorized branch.
6. Compare the actual identity format with IAM trust.
7. Obtain authorization for scoped trust remediation.
8. Retest and remove temporary privileges.

See incidents.md for the original authentication
incident and recovery record.

### Evidence Upload Failure

Symptoms:

- Assessment execution completes but upload fails.
- Missing evidence confirmation.
- S3 authorization or checksum errors.

Response:

1. Verify the monitoring identity.
2. Verify the evidence bucket configuration.
3. Verify the authorized evidence prefix.
4. Review the identity policy and boundary.
5. Investigate encryption or checksum errors.
6. Reassess after authorized remediation.

Do not classify an unconfirmed evidence upload
as successful evidence collection.

## 24. Infrastructure Lifecycle

The original implementation uses Terraform
for infrastructure deployment and reconciliation.

The provisioning role intentionally lacks
unrestricted resource deletion permissions.

A complete teardown procedure has not been
implemented or validated.

Versioned S3 buckets and retained CloudTrail
objects require deliberate lifecycle management.

Infrastructure retirement must include:

- Explicit administrative authorization.
- Evidence retention review.
- Required evidence export.
- Scheduled workflow disablement.
- Monitoring trust revocation.
- Infrastructure dependency review.
- Authorized resource removal.
- Final billing verification.

Do not execute an unreviewed terraform destroy
against the project environment.

## 25. Reproducibility Limitations

The original deployment was successfully
implemented and validated.

The following limitations remain:

- Administrative IAM bootstrap is manual.
- Bootstrap policies require target-account review.
- Terraform state is maintained locally.
- Repository identity defaults require overrides.
- The original AWS provider authentication
  issue required a temporary credential workaround.
- Independent deployment in a fresh account
  has not been tested.
- Automated infrastructure teardown is not validated.
- Existing AWS OIDC providers may require
  reconciliation before deployment.
- Alternative project names and regions require
  corresponding administrative policy changes.

This guide documents the implemented deployment
approach without claiming universal portability.

## 26. Supporting Documentation

- architecture.md — System architecture.
- requirements.md — Requirements traceability.
- control-mapping.md — Technical control definitions.
- security.md — Security architecture and threat model.
- operations.md — Operational procedures.
- incidents.md — Authentication incident record.
- remediation.md — Authorized configuration changes.

Deployment procedures should be reviewed whenever
infrastructure, dependencies, identity configuration,
or workflow behavior changes.


---

## Deployment-specific IAM user restriction

The Terraform deployment requires the lab_iam_username
input in the local terraform.tfvars file.

Example:

    lab_iam_username = "example-lab-user"

Replace the example with the actual IAM username for
the deployment account.

The current implementation assumes an IAM user without
a custom IAM path.

Terraform constructs the principal ARN using the
deployment account ID and supplied username.

Project bucket policies restrict direct access by this
principal to designated object retrieval and listing
operations.

This restriction does not apply to authorized assumed
roles and does not grant additional permissions.

The local terraform.tfvars file must remain excluded
from version control with permissions set to 0600.
