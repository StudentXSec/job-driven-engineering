
locals {
  account_id = data.aws_caller_identity.current.account_id

  name_prefix = "${var.project_name}-${var.environment}"

  evidence_bucket_name   = "${local.name_prefix}-evidence-${local.account_id}"
  test_bucket_name       = "${local.name_prefix}-test-${local.account_id}"
  cloudtrail_bucket_name = "${local.name_prefix}-cloudtrail-${local.account_id}"

  monitoring_role_name    = "CCM-Monitor"
  cloudtrail_name         = "${local.name_prefix}-trail"
  monitoring_boundary_arn = "arn:aws:iam::${local.account_id}:policy/CCM-MonitorBoundary"

  common_tags = {
    Project     = "ContinuousControlMonitoring"
    Environment = var.environment
    ManagedBy   = "Terraform"
    Purpose     = "SecurityControlAutomation"
  }
}
