# Infrastructure Decommissioning and Final Assurance

## 1. Closeout Summary

| Field | Value |
|---|---|
| Project | AWS Continuous Control Monitoring |
| Engineer | Chris Charles |
| Closeout date | December 29, 2026 |
| Environment | AWS laboratory |
| Decommissioning method | Controlled manual retirement |
| Infrastructure status | Decommissioned |
| Repository status | Public portfolio |
| Monitoring status | Disabled |
| Financial status | Preliminary review complete |

Following operational validation, security assurance, and public release, the project infrastructure was retired to eliminate unnecessary resource consumption and standing privileges while preserving engineering evidence and reusable source code.

## 2. Infrastructure Retirement

All project-specific AWS infrastructure was removed under an approved decommissioning scope.

| Resource | Final disposition |
|---|---|
| CloudTrail trail | Logging stopped; trail deleted |
| Test S3 bucket | Deleted |
| Evidence S3 bucket | Archived, emptied, and deleted |
| CloudTrail S3 bucket | Archived, emptied, and deleted |
| Monitoring IAM role | Trust isolated, sessions revoked, role deleted |
| Monitoring permissions boundary | Deleted |
| GitHub OIDC provider | Deleted |
| Provisioning IAM role | Sessions revoked, role deleted |

Read-only AWS API verification confirmed the absence of S3 buckets, CloudTrail trails, and IAM OIDC providers before retirement of the provisioning identity.

Final IAM console verification confirmed that three existing AWS service-linked roles remained.

## 3. Retained Account Security Controls

Account-level security improvements and the existing laboratory identity were intentionally retained for future engineering projects.

| Security control | Final state |
|---|---|
| Root MFA | Enabled |
| Root access keys | None |
| Laboratory IAM identity | Retained |
| Laboratory identity MFA | Enabled |
| Permanent laboratory access keys | None, owner confirmed |
| Minimum IAM password length | 14 characters |
| Password complexity requirements | Enabled |
| Password reuse prevention | 24 passwords |
| Default EBS encryption | Enabled in us-east-1 |
| AWS budget monitoring | Retained |
| AWS cost anomaly detection | Retained |

Existing laboratory group permissions were preserved. Broad inherited S3 permissions remain a documented laboratory limitation.

## 4. Evidence Preservation and Recovery

Evidence was preserved before destructive infrastructure operations.

| Evidence category | Preserved quantity |
|---|---:|
| Formal assessment records | 20 |
| Supplemental assessment records | 1 |
| CloudTrail log versions | 4,335 |
| CloudTrail digest versions | 6,565 |
| S3 folder-marker versions | 2 |
| Total CloudTrail object versions | 10,902 |
| Historical CloudTrail object versions | 3 |
| CloudTrail payload bytes | 13,643,012 |
| Retired Terraform artifacts | 7 |

The three historical CloudTrail versions are included in the total object-version count.

CloudTrail archival used version-specific S3 retrieval, concurrent Python processing, gzip and JSON validation, SHA-256 integrity manifests, and cloud-to-local inventory reconciliation.

Three AES-256 encrypted disk images were created:

- Assessment evidence archive
- CloudTrail archive
- Historical Terraform archive

Each encrypted archive was mounted in read-only mode and recovery-tested against its corresponding evidence manifest. All tested artifacts passed size and SHA-256 verification.

The encrypted images were subsequently unmounted and restricted to owner-only read/write permissions.

Raw evidence, infrastructure identifiers, state files, and private manifests remain outside the public repository.

## 5. Automation and Identity Cleanup

The GitHub Actions monitoring workflow was manually disabled before infrastructure retirement.

All six project-specific repository secrets were removed and their absence verified.

The non-sensitive AWS region variable and workflow source were retained for future reproducibility.

The obsolete provisioning CLI profile was removed after backing up the local AWS configuration. The default login-based authentication profile was preserved.

## 6. Terraform State Retirement

Infrastructure was manually decommissioned rather than destroyed through Terraform.

Historical Terraform state, private variable values, and saved execution plans were archived, checksum-verified, encrypted, and removed from the active workspace.

| Artifact category | Retired quantity |
|---|---:|
| Terraform state and backup | 2 |
| Saved execution plans | 4 |
| Private variable configuration | 1 |
| Total | 7 |

The historical archive contained 232,209 bytes of verified Terraform artifacts.

All eight Terraform source files and the provider dependency lock file were retained.

Post-retirement checks confirmed:

- No active Terraform state files remained in the project configuration directory.
- No saved execution plans or private tfvars remained.
- Terraform formatting checks passed.
- Terraform configuration validation passed.
- The Git working tree was clean before documentation changes.

Historical state must not be treated as current infrastructure state or reused for deployment.

Any future deployment requires fresh authorization, configuration, cost review, and infrastructure planning.

## 7. Financial Assurance

Financial closeout was performed on December 29, 2026.

| Platform | Reported gross usage | Credits and discounts | Estimated net cost |
|---|---:|---:|---:|
| AWS | $0.06 | $0.06 | $0.00 |
| GitHub Actions | $0.27 | $0.27 | $0.00 |
| Combined | $0.33 | $0.33 | $0.00 |

AWS promotional credits remaining were estimated at $119.94.

The existing AWS budget remained healthy, with no detected cost anomalies.

GitHub retained its five zero-dollar spending restrictions and included usage alerts.

AWS figures represent account-wide month-to-date usage. GitHub usage was attributed to the project repository. These figures are preliminary and do not represent finalized invoices or independently isolated project costs.

## 8. Operational Results Preserved

The original formal assessment dataset remains unchanged.

| Metric | Result |
|---|---:|
| Automated security controls | 10 |
| Automated software tests passed | 225 |
| Formal assessments | 20 |
| Formal control evaluations | 360 |
| Passing evaluations | 357 |
| Failed evaluations | 3 |
| Operational errors | 0 |
| Historical control pass rate | 99.17% |
| Scheduled control pass rate | 100% |
| Planned observation dates covered | 13 of 14 |

The supplemental assessment was archived separately and excluded from the frozen formal assessment dataset.

The observed control pass rate is not a certification of SOC 2 compliance or overall account security.

## 9. Residual Risks and Assurance Limitations

- One planned scheduled observation date was missed.
- CloudTrail signed digest-chain validation was not performed.
- SHA-256 verification establishes consistency with recorded manifests, not independent evidence authenticity.
- Encrypted backups and plaintext archival copies remain on the same physical device.
- Off-device backup redundancy has not been established.
- Previously issued IAM sessions were revoked through AWS, but old credentials were not independently tested afterward.
- Historical Terraform state was retired rather than refreshed against the deleted infrastructure.
- Billing data may lag behind actual usage.
- A fresh deployment into an independent AWS account has not been validated.

## 10. Final Disposition

The project has completed its planned engineering lifecycle, including infrastructure provisioning, security control automation, operational monitoring, controlled failure and remediation, evidence preservation, public release, and controlled decommissioning.

The original assessment findings, observation coverage limitations, and historical engineering records remain preserved.

The repository is retained as a public engineering portfolio. No active project deployment is maintained.

Future infrastructure work must begin with a new deployment authorization and review rather than restoration of retired operational state.

**Engineering by Chris Charles — StudentX**

*Build. Automate. Secure.*