
# AWS Continuous Control Monitoring — Final Assessment Report

## 1. Assessment Overview

| Attribute | Value |
|---|---|
| Project | AWS Continuous Control Monitoring |
| Environment | Authorized AWS lab |
| Assessment period | December 13–28, 2026 |
| Scheduled observation window | December 14–27, 2026 |
| Supplemental monitoring | December 28, 2026 |
| Evidence verification date | December 29, 2026 |
| Report status | Final |
| Engineer | Chris Charles |

## 2. Executive Summary

The AWS Continuous Control Monitoring system successfully demonstrated automated security control evaluation, configuration failure detection, remediation validation, scheduled monitoring, and evidence integrity verification.

Twenty stored assessment records were independently retrieved and verified using an authorized evidence-reading identity separate from the automated monitoring role.

The system completed 360 control evaluations across 10 unique security controls, with no evaluation errors.

Three failed evaluations were recorded during initial baseline testing and controlled failure validation. All identified findings were successfully remediated and retested.

All 15 scheduled assessments returned a 100% control pass rate.

## 3. Final Assessment Metrics

| Metric | Result |
|---|---:|
| Unique security controls | 10 |
| Evaluations per assessment | 18 |
| Verified assessment records | 20 |
| Manual assessments | 5 |
| Scheduled assessments | 15 |
| Total evaluations | 360 |
| Passing evaluations | 357 |
| Failed evaluations | 3 |
| Evaluation errors | 0 |
| Not-applicable evaluations | 0 |
| Historical pass rate | 99.17% |
| Scheduled pass rate | 100.00% |
| Latest assessment pass rate | 100.00% |
| Verified evidence records | 20/20 |

The historical pass rate is calculated as 357 passing evaluations divided by 360 total applicable evaluations.

## 4. Historical Assessment Results

All timestamps are UTC.

| Completed (UTC) | Assessment type | Pass | Fail | Error | Pass rate |
|---|---|---:|---:|---:|---:|
| Dec 13 22:51:44 | Initial baseline | 16 | 2 | 0 | 88.89% |
| Dec 13 23:28:54 | Account remediation | 18 | 0 | 0 | 100% |
| Dec 13 23:39:05 | Controlled failure | 17 | 1 | 0 | 94.44% |
| Dec 13 23:52:25 | Terraform recovery | 18 | 0 | 0 | 100% |
| Dec 14 03:59:34 | Access-hardening validation | 18 | 0 | 0 | 100% |
| Dec 15 10:50:10 | Scheduled | 18 | 0 | 0 | 100% |
| Dec 16 06:34:28 | Scheduled | 18 | 0 | 0 | 100% |
| Dec 16 21:45:12 | Scheduled | 18 | 0 | 0 | 100% |
| Dec 17 18:27:16 | Scheduled | 18 | 0 | 0 | 100% |
| Dec 18 18:08:29 | Scheduled | 18 | 0 | 0 | 100% |
| Dec 19 17:38:23 | Scheduled | 18 | 0 | 0 | 100% |
| Dec 20 17:46:34 | Scheduled | 18 | 0 | 0 | 100% |
| Dec 21 21:40:47 | Scheduled | 18 | 0 | 0 | 100% |
| Dec 22 19:55:50 | Scheduled | 18 | 0 | 0 | 100% |
| Dec 23 19:36:57 | Scheduled | 18 | 0 | 0 | 100% |
| Dec 24 19:31:32 | Scheduled | 18 | 0 | 0 | 100% |
| Dec 25 19:20:13 | Scheduled | 18 | 0 | 0 | 100% |
| Dec 26 18:05:33 | Scheduled | 18 | 0 | 0 | 100% |
| Dec 27 18:29:22 | Scheduled | 18 | 0 | 0 | 100% |
| Dec 28 23:23:35 | Supplemental scheduled | 18 | 0 | 0 | 100% |
| **Total** | **20 assessments** | **357** | **3** | **0** | **99.17%** |

Assessment classifications were reconciled against the observed workflow execution history and known manual validation events.

Timestamps have been shortened to whole seconds for readability.

## 5. Security Findings and Remediation

| Control | Finding | Classification | Resolution |
|---|---|---|---|
| IAM-03 | IAM password policy did not meet the defined baseline | Initial configuration finding | Password policy configured and retested |
| EC2-01 | Default EBS encryption was disabled | Initial configuration finding | Regional default encryption enabled and retested |
| S3-03 | Versioning suspended on the dedicated test bucket | Deliberately introduced failure | Terraform reconciliation and successful retest |

### Controlled Failure Validation

The dedicated test bucket was used to demonstrate the complete detection and recovery lifecycle.

1. Establish a healthy assessment baseline.
2. Suspend versioning on the dedicated test bucket.
3. Detect the configuration change.
4. Confirm the expected S3-03 control failure.
5. Restore the desired configuration through Terraform.
6. Execute a subsequent assessment.
7. Verify recovery to 100% passing evaluations.
8. Independently verify the resulting evidence.

The evidence and CloudTrail buckets were not subjected to the deliberate failure.

Detailed change records are available in [Remediation](../docs/remediation.md).

## 6. Scheduled Monitoring Reliability

The monitoring workflow was configured with a daily schedule of 13:17 UTC.

The original observation window was December 14–27, 2026, measured using the America/Chicago time zone.

| Operational metric | Result |
|---|---:|
| Observation window | 14 calendar days |
| Scheduled assessments within window | 14 |
| Distinct local dates covered | 13 |
| Local calendar date coverage | 92.86% |
| Supplemental scheduled assessments | 1 |
| Total scheduled assessments | 15 |
| Scheduled control evaluations | 270 |
| Scheduled control failures | 0 |
| Scheduled evaluation errors | 0 |

No scheduled assessment completed on December 14 local time. Two scheduled assessments completed on December 16.

The exact cause of the scheduling irregularity was not established.

The observation window has concluded, but uninterrupted daily assessment coverage was not achieved. The supplemental assessment does not retroactively close the missed-date gap.

Production implementations should include missed-run detection, execution deadlines, operational alerting, and recovery procedures.

## 7. Evidence Integrity and Preservation

The historical reporting utility retrieved and verified the stored assessment records using an authorized evidence-reading identity.

Verification included:

- S3 object version identification.
- Server-side encryption validation.
- Object content-length validation.
- SHA-256 object checksum comparison.
- SHA-256 metadata comparison.
- Assessment identifier validation.
- Assessment schema and control inventory validation.
- Recalculation of historical assessment metrics.

All 20 stored records passed verification.

The original JSON evidence was subsequently downloaded to a restricted local archive outside the source repository.

A separate archive verification process reconciled the downloaded filenames against the historical CSV report and compared each file against its corresponding S3 object metadata.

The evidence manifest preserves filenames, S3 object keys, version identifiers, SHA-256 digests, content lengths, and encryption information.

| Preservation artifact | Status |
|---|---|
| Original JSON evidence | 20 records preserved |
| Historical Markdown report | Preserved |
| Historical CSV report | Preserved |
| Evidence integrity manifest | Created |
| Local evidence permissions | Owner-only access |

The original evidence and manifest are excluded from public-facing materials.

Published [evidence samples](../evidence/samples/README.md) are sanitized derivatives, not original AWS evidence.

## 8. Acceptance Assessment

| Engineering objective | Outcome |
|---|---|
| Implement 10 automated security controls | Achieved |
| Deploy reproducible project infrastructure | Achieved within lab scope |
| Implement federated monitoring authentication | Achieved |
| Generate timestamped security evidence | Achieved |
| Verify stored evidence integrity | Achieved |
| Demonstrate controlled failure detection | Achieved |
| Demonstrate remediation and recovery | Achieved |
| Complete scheduled observation window | Concluded with documented coverage gap |
| Generate historical assessment reports | Achieved |
| Preserve original evidence | Achieved |

## 9. Limitations

- Assessments represent point-in-time observations of explicitly configured resources.
- A passing control does not establish comprehensive account security.
- Missing assessments do not establish compliance.
- GitHub Actions scheduling is best-effort.
- Evidence hashes establish integrity against recorded digest values, not independent authenticity.
- S3 versioning and local archives do not constitute immutable evidence storage.
- Distinct operational identities are administered by one operator.
- Historical verification covers the identified assessment records, not every possible historical object version.
- Control mappings are illustrative and do not establish SOC 2 certification.
- Results do not represent an independent audit or formal compliance attestation.

## 10. Conclusion

The implementation demonstrated automated AWS security control monitoring, evidence collection, controlled failure detection, infrastructure reconciliation, and verified remediation.

All 20 stored assessment records passed evidence integrity verification. The final assessment and all 15 scheduled assessments returned a 100% control pass rate.

The scheduled observation window concluded with one documented local calendar date coverage gap.

The project provides a validated lab-scale foundation for cloud security automation, infrastructure engineering, and evidence-driven governance.

---

**Build. Automate. Secure.**

Engineering by Chris Charles | StudentX
