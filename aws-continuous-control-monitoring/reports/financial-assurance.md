
# AWS Continuous Control Monitoring — Financial Assurance Report

## 1. Financial Review Overview

| Attribute | Value |
|---|---|
| Project | AWS Continuous Control Monitoring |
| Environment | Authorized AWS lab |
| Financial review date | December 29, 2026 |
| Billing period | December 2026, month-to-date |
| Engineer | Chris Charles |
| Currency | USD |

## 2. Executive Summary

The implementation demonstrated automated cloud security monitoring using a cost-conscious architecture without requiring continuously running compute infrastructure.

AWS account-level usage and GitHub repository-level consumption were reviewed to establish observed expenditure, available credits, billing safeguards, and residual financial risks.

Combined gross metered usage was $0.32, with no observed out-of-pocket expenditure at the time of review.

AWS promotional credits and GitHub included usage covered the recorded charges.

These figures are preliminary month-to-date observations rather than finalized monthly invoices.

## 3. Financial Reconciliation

| Platform | Gross usage | Credits or included discounts | Net expenditure |
|---|---:|---:|---:|
| AWS | $0.06 | $0.06 | $0.00 |
| GitHub | $0.26 | $0.26 | $0.00 |
| **Combined** | **$0.32** | **$0.32** | **$0.00** |

AWS figures represent account-level expenditure.

GitHub figures were attributed to the job-driven-engineering repository.

The combined total therefore represents observed expenditure across the reviewed environments, not independently isolated project accounting.

## 4. AWS Consumption Analysis

### Account and Credit Status

| Metric | Observed value |
|---|---:|
| Account plan | AWS Free Plan |
| Current month gross usage | $0.06 |
| Previous month expenditure | $0.00 |
| Total promotional credits issued | $120.00 |
| Estimated credits consumed | $0.06 |
| Estimated remaining credits | $119.94 |
| Net current month charges | $0.00 |

The AWS Free Plan remained active at the time of review.

Promotional credit expiration and Free Plan expiration are separate lifecycle considerations.

### Amazon S3 Usage

Amazon S3 was the primary visible contributor to AWS gross charges.

| Usage category | Recorded consumption | Estimated gross cost |
|---|---:|---:|
| Tier 1 requests | 10,689 | $0.053445 |
| Tier 2 requests | 7,759 | $0.003104 |
| Storage | 0.004 GB-month | $0.000092 |
| **Estimated total** | | **$0.056641** |

The estimated total reconciles to approximately $0.06 after rounding.

More than 99% of the calculated S3 expenditure was attributable to API requests rather than stored data volume.

This illustrates that request frequency can dominate storage costs in low-volume automated monitoring environments.

The figures represent regional account-level S3 consumption and were not independently attributed to individual project buckets.

### Other Observed Usage

A small number of AWS Payment Cryptography requests appeared in the account billing details.

The displayed charge rounded to $0.00.

Payment Cryptography was not intentionally provisioned as part of the project. The origin of these requests was not established during the financial review.

No attribution to the monitoring implementation is asserted.

## 5. GitHub Actions Consumption

| Metric | Observed value |
|---|---:|
| Account plan | GitHub Free |
| Gross metered usage | $0.26 |
| Included usage discounts | $0.26 |
| Net billable usage | $0.00 |
| Monthly included monetary allowance | $12.00 |
| Remaining included allowance | $11.74 |
| Included allowance consumed | 2.17% |
| Reported storage consumption | 0 GB |
| Included storage allowance | 0.5 GB |

The GitHub billing overview was used as the authoritative source for aggregate consumption.

Individual daily usage values may differ when summed because of display rounding.

Repository-level billing information attributed the recorded usage to job-driven-engineering.

## 6. Cost-Conscious Architecture

The project deliberately avoids infrastructure components that would introduce unnecessary recurring expenditure.

| Architecture decision | Financial rationale |
|---|---|
| GitHub-hosted workflow execution | Avoid dedicated monitoring servers |
| Scheduled assessments | Limit unnecessary continuous execution |
| Python and Boto3 | Direct AWS API integration |
| Amazon S3 evidence storage | Low-volume object storage |
| SSE-S3 encryption | Avoid customer-managed KMS key charges |
| GitHub OIDC authentication | Avoid permanent CI/CD access keys |
| No running EC2 instances | Avoid persistent compute charges |
| No NAT gateways | Avoid recurring gateway and processing charges |
| Evidence lifecycle policies | Limit long-term storage accumulation |
| CloudTrail management event logging | Support operational visibility without unnecessary additional event collection |

These decisions reflect the requirements and scale of the lab environment.

They are not universal recommendations for production architectures.

## 7. Financial Guardrails

### AWS

| Safeguard | Observed status |
|---|---|
| Monthly budget | $1.00 |
| Actual expenditure alert threshold | Greater than $0.01 |
| Budget health | Healthy |
| Budget notification recipient | Verified |
| Cost anomaly monitoring | Active |
| Detected cost anomalies | None reported |
| Automatic budget enforcement actions | Not configured |

AWS Budgets provides expenditure visibility and notifications.

The configured budget is not a hard spending cap.

Alert delivery following an actual threshold breach was not tested.

The observed budget expenditure remained at $0.00 despite gross metered usage. The precise treatment of promotional credits within the budget configuration was not independently established.

### GitHub

| Spending category | Configured budget | Usage blocking |
|---|---:|---|
| Actions | $0.00 | Enabled |
| Codespaces | $0.00 | Enabled |
| Packages | $0.00 | Enabled |
| Git LFS | $0.00 | Enabled |
| All AI Credit SKUs | $0.00 | Enabled |

Included usage notifications were enabled.

The configured spending restrictions were reviewed through the billing interface. Enforcement through deliberate paid-usage attempts was not tested.

## 8. Residual Financial Risks

| Risk | Recommended treatment |
|---|---|
| Promotional credit expiration | Review credit and account plan expiration dates |
| Increasing API request volume | Monitor request-level consumption trends |
| Evidence and log accumulation | Maintain lifecycle policies and review retention requirements |
| Workflow execution growth | Monitor GitHub included usage consumption |
| Delayed billing information | Reconcile against finalized invoices |
| Unexpected service usage | Investigate unfamiliar billing entries |
| Account-level cost attribution | Implement project-specific cost allocation where supported |
| Budget notification failure | Validate alert delivery through an authorized test |

No billing configuration changes were made during the final financial review.

## 9. Production FinOps Considerations

A production implementation would require additional financial governance, including:

- Resource tagging and cost allocation standards.
- Separate account or workload-level expenditure attribution.
- Gross and net cost monitoring.
- Budget ownership and escalation procedures.
- Forecasting and consumption trend analysis.
- Unit economics based on verified workload-level costs.
- Evidence retention cost modeling.
- Architecture and service selection reviews.
- Automated financial anomaly investigation.

The observed lab expenditure should not be extrapolated directly to enterprise-scale monitoring.

## 10. Limitations

- Financial figures represent month-to-date observations.
- Final invoice settlement was not available at the time of review.
- AWS costs were not independently isolated to the project.
- Promotional credits and included usage may not remain available indefinitely.
- Zero net expenditure does not imply zero infrastructure consumption.
- Budget notifications and spending enforcement were not tested through intentional charge generation.
- The review does not include the financial value of engineering time.
- Original billing screenshots are retained privately.

## 11. Conclusion

The project demonstrated a cost-conscious approach to cloud security automation.

Observed gross metered usage totaled $0.32, with $0.00 in net expenditure at the time of review.

Financial safeguards, promotional credits, included usage, and architecture decisions were reviewed alongside technical and operational results.

The implementation demonstrates foundational FinOps awareness through consumption analysis, cost visibility, financial guardrails, and documented cost attribution limitations.

---

**Build. Automate. Secure.**

Engineering by Chris Charles | StudentX
