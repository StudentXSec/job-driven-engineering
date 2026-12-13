
output "aws_region" {
  description = "AWS region used for control monitoring."
  value       = var.aws_region
}

output "evidence_bucket_name" {
  description = "S3 bucket used to store compliance evidence."
  value       = aws_s3_bucket.project["evidence"].id
}

output "test_bucket_name" {
  description = "S3 bucket used for controlled failure testing."
  value       = aws_s3_bucket.project["test"].id
}

output "cloudtrail_bucket_name" {
  description = "S3 bucket used to store CloudTrail audit logs."
  value       = aws_s3_bucket.project["cloudtrail"].id
}

output "monitored_buckets" {
  description = "S3 buckets included in control monitoring."

  value = {
    for key, bucket in aws_s3_bucket.project :
    key => bucket.id
  }
}

output "cloudtrail_name" {
  description = "CloudTrail trail evaluated by the monitoring engine."
  value       = aws_cloudtrail.project.name
}

output "monitoring_role_arn" {
  description = "IAM role assumed by GitHub Actions through OIDC."
  value       = aws_iam_role.monitor.arn
}

output "github_oidc_provider_arn" {
  description = "GitHub Actions OIDC identity provider."
  value       = aws_iam_openid_connect_provider.github.arn
}
