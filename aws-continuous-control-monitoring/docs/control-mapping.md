# Continuous Control Monitoring — Control Mapping

## 1. Purpose

This document defines the technical security controls
implemented by the AWS Continuous Control Monitoring
system and their supporting relationships to the
SOC 2 Trust Services Criteria.

The mappings demonstrate how automated cloud configuration
assessments can contribute to organizational security
and compliance objectives.

They do not establish full satisfaction of any individual
Trust Services Criterion.

## 2. Framework Reference

Framework: AICPA Trust Services Criteria.

Reference version: 2017 Trust Services Criteria
with Revised Points of Focus — 2022.

Primary category: Security.

Supporting category: Availability, where applicable.

Official reference:

https://www.aicpa-cima.com/resources/download/2017-trust-services-criteria-with-revised-points-of-focus-2022

The mappings in this document are project-specific
engineering interpretations rather than official
AICPA mappings.

## 3. Control Mapping Matrix

| Control ID | Technical Control | Supporting Criteria | Scope |
|---|---|---|---|
| IAM-01 | Root MFA enabled | CC6.1 | AWS account |
| IAM-02 | No root access keys | CC6.1 | AWS account |
| IAM-03 | IAM password policy | CC6.1 | AWS account |
| LOG-01 | CloudTrail logging | CC7.2 | Designated trail |
| S3-01 | Public access blocking | CC6.1, CC6.6 | Three project buckets |
| S3-02 | Default encryption | CC6.1 | Three project buckets |
| S3-03 | Bucket versioning | A1.2 | Three project buckets |
| S3-04 | Secure transport | CC6.7 | Three project buckets |
| NET-01 | Administrative network access | CC6.6 | Scoped region |
| EC2-01 | EBS encryption by default | CC6.1 | Scoped region |

The monitoring system as a whole additionally supports
CC7.1 through periodic detection of insecure configuration
changes.

S3 versioning supports recovery capabilities relevant
to A1.2 when Availability is within the engagement scope.

Versioning alone does not establish a complete backup
or disaster recovery capability.

## 4. Control Classification

The automated assessment engine performs detective
control activities.

It evaluates whether underlying preventive or recovery
mechanisms are configured as expected.

| Control | Underlying Mechanism |
|---|---|
| IAM-01 | Preventive |
| IAM-02 | Preventive |
| IAM-03 | Preventive |
| LOG-01 | Detective and investigative support |
| S3-01 | Preventive |
| S3-02 | Preventive |
| S3-03 | Recovery support |
| S3-04 | Preventive |
| NET-01 | Preventive |
| EC2-01 | Preventive |

The monitoring engine detects configuration deficiencies
but does not automatically enforce or remediate them.

## 5. Detailed Control Definitions

### IAM-01 — Root MFA Enabled

Objective:

Reduce the risk of unauthorized root account access.

Risk:

Compromise of the AWS root account could expose the
entire account to unauthorized administrative actions.

Assessment scope:

AWS account.

AWS API:

- iam:GetAccountSummary

Pass condition:

AccountMFAEnabled equals 1.

Fail condition:

Root MFA is not reported as enabled.

Evidence:

- Account MFA configuration indicator.
- Evaluation result.
- Evaluation timestamp.

Remediation:

An authorized account administrator enables root MFA.

Implementation:

src/checks/iam.py

Supporting criterion:

CC6.1 — Logical access protection.

Limitations:

This check does not establish MFA device strength,
phishing resistance, recovery security, or MFA
coverage for other identities.

### IAM-02 — No Root Access Keys

Objective:

Reduce exposure associated with permanent root
programmatic credentials.

Risk:

Compromised root access keys could enable unrestricted
programmatic access to the AWS account.

Assessment scope:

AWS account.

AWS API:

- iam:GetAccountSummary

Pass condition:

AccountAccessKeysPresent equals 0.

Fail condition:

Root access keys are reported as present.

Evidence:

- Root access key presence indicator.
- Evaluation result.
- Evaluation timestamp.

Remediation:

An authorized administrator investigates and removes
unnecessary root access keys through an approved process.

Implementation:

src/checks/iam.py

Supporting criterion:

CC6.1 — Credential and logical access protection.

Limitations:

This check does not assess IAM user access keys,
credential rotation, or previously exposed credentials.

### IAM-03 — IAM Password Policy Baseline

Objective:

Establish a defined password configuration baseline
for IAM users.

Risk:

Weak password configurations may increase exposure
to credential compromise.

Assessment scope:

AWS account.

AWS API:

- iam:GetAccountPasswordPolicy

Pass conditions:

- Minimum password length of at least 14 characters.
- Uppercase characters required.
- Lowercase characters required.
- Numbers required.
- Symbols required.
- Password reuse prevention of at least 24 passwords.

Fail conditions:

- No custom IAM password policy exists.
- One or more defined baseline conditions are unmet.

Evidence:

- Observed password policy configuration.
- Evaluation result.
- Evaluation timestamp.

Remediation:

An authorized administrator updates the account
password policy following impact review.

Implementation:

src/checks/iam.py

Supporting criterion:

CC6.1 — Authentication protection.

Limitations:

The password settings represent a project-specific
lab baseline, not a mandatory SOC 2 password standard.

The control does not evaluate federated identity
provider policies, root passwords, or actual password
strength.

### LOG-01 — CloudTrail Logging

Objective:

Maintain AWS management activity logging to support
security monitoring and investigations.

Risk:

Missing or incomplete activity logs may reduce
visibility into unauthorized changes and incidents.

Assessment scope:

Designated CloudTrail trail.

AWS APIs:

- cloudtrail:DescribeTrails
- cloudtrail:GetTrailStatus
- cloudtrail:GetEventSelectors

Pass conditions:

- Designated trail exists.
- Logging is active.
- Multi-region logging is enabled.
- Global service events are included.
- Log file validation is enabled.
- Management event coverage meets the defined baseline.
- Log destination matches the configured bucket.

Fail condition:

One or more required logging conditions are unmet.

Evidence:

- Trail configuration.
- Logging status.
- Event selector configuration.
- Destination configuration.
- Evaluation result.
- Evaluation timestamp.

Remediation:

An authorized infrastructure administrator restores
the expected CloudTrail configuration.

Implementation:

src/checks/cloudtrail.py

Supporting criterion:

CC7.2 — System monitoring.

Limitations:

The control does not independently verify every log
delivery, validate the digest chain, or analyze logs
for malicious activity.

Advanced event selector configurations are outside
the implemented evaluation logic.

### S3-01 — Public Access Blocking

Objective:

Reduce unintended public access to project S3 buckets.

Risk:

Publicly accessible storage may expose sensitive
information to unauthorized parties.

Assessment scope:

Evidence, test, and CloudTrail buckets.

AWS API:

- s3:GetPublicAccessBlock

Pass conditions:

All four bucket-level public access block settings
are enabled:

- BlockPublicAcls.
- IgnorePublicAcls.
- BlockPublicPolicy.
- RestrictPublicBuckets.

Fail condition:

The required configuration is missing or incomplete.

Evidence:

- Observed public access block settings.
- Evaluation result.
- Evaluation timestamp.

Remediation:

Restore all four settings through authorized
infrastructure management.

Implementation:

src/checks/s3.py

Supporting criteria:

- CC6.1 — Logical access protection.
- CC6.6 — Protection against external threats.

Limitations:

The control evaluates bucket-level configuration,
not every effective access path.

It does not comprehensively assess access points,
cross-account access, or authorized external identities.

### S3-02 — Default Encryption at Rest

Objective:

Ensure project buckets have approved default
server-side encryption configured.

Risk:

Insufficient encryption controls may increase
exposure of stored information.

Assessment scope:

Evidence, test, and CloudTrail buckets.

AWS API:

- s3:GetBucketEncryption

Pass condition:

Default encryption configuration uses an approved
algorithm:

- AES256.
- aws:kms.
- aws:kms:dsse.

Fail condition:

Required encryption configuration is missing
or does not satisfy the approved baseline.

Evidence:

- Observed default encryption configuration.
- Evaluation result.
- Evaluation timestamp.

Remediation:

Restore an approved default encryption configuration.

Implementation:

src/checks/s3.py

Supporting criterion:

CC6.1 — Protection of information assets.

Limitations:

The check evaluates default bucket encryption rather
than the encryption status of every stored object.

It does not evaluate KMS key governance, key rotation,
or key policy effectiveness.

### S3-03 — Bucket Versioning

Objective:

Support recovery from unintended object changes
or deletion.

Risk:

Loss or modification of stored information may
reduce recovery capability and evidence availability.

Assessment scope:

Evidence, test, and CloudTrail buckets.

AWS API:

- s3:GetBucketVersioning

Pass condition:

Versioning status equals Enabled.

Fail condition:

Versioning is suspended or not enabled.

Evidence:

- Observed versioning status.
- Evaluation result.
- Evaluation timestamp.

Remediation:

Restore bucket versioning through authorized
infrastructure management.

Implementation:

src/checks/s3.py

Supporting criterion:

A1.2 — Availability and recovery support,
when Availability is in scope.

Limitations:

Versioning does not establish immutable storage,
complete backup coverage, or successful restoration.

Authorized identities may still be able to delete
object versions.

### S3-04 — Secure Transport

Objective:

Require secure transport for project bucket access.

Risk:

Unencrypted communication may expose information
during transmission.

Assessment scope:

Evidence, test, and CloudTrail buckets.

AWS API:

- s3:GetBucketPolicy

Pass condition:

The bucket policy contains the expected explicit
deny statement for insecure transport.

The implemented policy pattern requires:

- Effect: Deny.
- Wildcard principal.
- Action covering all S3 actions.
- Both bucket and object resource scopes.
- aws:SecureTransport set to false.
- No additional restrictive conditions that narrow
  the expected deny statement.

Fail condition:

The expected deny statement is missing or does
not match the supported policy pattern.

Evidence:

- Relevant bucket policy configuration.
- Evaluation result.
- Evaluation timestamp.

Remediation:

Restore the approved secure transport bucket policy.

Implementation:

src/checks/s3.py

Supporting criterion:

CC6.7 — Protection of information in transit.

Limitations:

The evaluator recognizes a deliberately constrained
policy pattern.

It is not a comprehensive IAM policy analysis engine.

Other valid policy designs may require additional
evaluation logic.

### NET-01 — Administrative Network Access

Objective:

Reduce unrestricted network exposure of SSH and RDP.

Risk:

Internet-wide administrative access may increase
exposure to unauthorized access attempts.

Assessment scope:

Security group rules in the configured AWS region.

AWS API:

- ec2:DescribeSecurityGroupRules

Pass condition:

No unrestricted inbound rule permits SSH or RDP
from either of the following sources:

- 0.0.0.0/0
- ::/0

The evaluator considers TCP port ranges covering
ports 22 or 3389 and rules allowing all protocols.

Fail condition:

At least one matching unrestricted inbound rule
is identified.

Evidence:

- Relevant security group rule findings.
- Evaluation result.
- Evaluation timestamp.

Remediation:

An authorized network administrator restricts
unnecessary administrative access.

Implementation:

src/checks/ec2.py

Supporting criterion:

CC6.6 — Protection against external threats.

Limitations:

This check does not evaluate all network ports,
routing, network ACLs, prefix lists, or effective
end-to-end network reachability.

It is not a comprehensive network exposure assessment.

### EC2-01 — EBS Encryption by Default

Objective:

Establish encryption as the default configuration
for newly created EBS volumes.

Risk:

Unencrypted storage may expose workload information.

Assessment scope:

Configured AWS region.

AWS API:

- ec2:GetEbsEncryptionByDefault

Pass condition:

EbsEncryptionByDefault equals true.

Fail condition:

EBS encryption by default is disabled.

Evidence:

- Observed regional encryption default.
- Evaluation result.
- Evaluation timestamp.

Remediation:

An authorized account administrator enables EBS
encryption by default in the approved region.

Implementation:

src/checks/ec2.py

Supporting criterion:

CC6.1 — Protection of information assets.

Limitations:

This setting does not retroactively encrypt existing
volumes.

The check does not evaluate individual EBS volumes,
snapshots, or KMS key governance.

## 6. Assessment Frequency and Responsibility

| Attribute | Implementation |
|---|---|
| Assessment frequency | Daily |
| Execution mechanism | GitHub Actions |
| Manual execution | Supported |
| Control evaluator | CCM-Monitor |
| Infrastructure remediation | Authorized provisioning identity |
| Account-level remediation | Authorized account administrator |
| Evidence verification | Separate authorized AWS identity |
| Historical reporting | On demand |

All ten controls follow the same scheduled assessment
frequency.

The lab uses distinct operational identities controlled
by one operator.

Production environments should assign independent
control owners, reviewers, and remediation authorities.

## 7. Evaluation Outcome Handling

| Outcome | Required Response |
|---|---|
| PASS | Record evidence and continue monitoring |
| FAIL | Investigate and authorize remediation |
| ERROR | Investigate evaluation reliability |
| N/A | Document applicability justification |

An evaluation error must not be interpreted as
evidence that a control is operating effectively.

Remediation should be followed by reassessment and
independent evidence verification.

## 8. Demonstrated Control Failures

| Control | Finding | Recovery |
|---|---|---|
| IAM-03 | Required custom password policy absent | Authorized account-level remediation |
| EC2-01 | Regional encryption default disabled | Authorized regional remediation |
| S3-03 | Test bucket versioning deliberately suspended | Terraform configuration recovery |

All three findings were followed by successful
reassessment.

The deliberate failure exercise affected only the
designated test bucket.

See remediation.md for the complete change records
and recovery validation.

## 9. Framework Coverage Limitations

This implementation provides supporting technical
evidence for selected Trust Services Criteria.

It does not assess the complete criteria or the
full organizational control environment.

Additional organizational capabilities would include:

- Formal governance and accountability.
- Risk assessment.
- Access authorization and periodic reviews.
- Security awareness training.
- Vendor risk management.
- Incident response.
- Change management.
- Business continuity.
- Backup and restoration testing.
- Independent control testing.

A passing automated assessment does not establish
that these organizational capabilities exist or
operate effectively.

## 10. Assurance Statement

The control mappings are illustrative and scoped
to the implemented AWS lab.

The project does not constitute a SOC 2 examination,
attestation, certification, or formal determination
of compliance.

Assessment results represent observed configuration
at a specific point in time.

The fourteen-day observation period remains an
engineering project acceptance requirement rather
than a formal SOC 2 examination period.
