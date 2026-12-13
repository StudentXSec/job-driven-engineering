
# Construct the expected CloudTrail ARN without
# introducing a circular resource dependency.
locals {
  cloudtrail_arn = "arn:aws:cloudtrail:${var.aws_region}:${local.account_id}:trail/${local.cloudtrail_name}"
}

# Authorize CloudTrail to deliver audit logs.
data "aws_iam_policy_document" "cloudtrail" {
  source_policy_documents = [
    data.aws_iam_policy_document.secure_transport["cloudtrail"].json
  ]

  statement {
    sid    = "AWSCloudTrailAclCheck"
    effect = "Allow"

    principals {
      type        = "Service"
      identifiers = ["cloudtrail.amazonaws.com"]
    }

    actions = ["s3:GetBucketAcl"]

    resources = [
      aws_s3_bucket.project["cloudtrail"].arn
    ]

    condition {
      test     = "StringEquals"
      variable = "aws:SourceArn"
      values   = [local.cloudtrail_arn]
    }
  }

  statement {
    sid    = "AWSCloudTrailWrite"
    effect = "Allow"

    principals {
      type        = "Service"
      identifiers = ["cloudtrail.amazonaws.com"]
    }

    actions = ["s3:PutObject"]

    resources = [
      "${aws_s3_bucket.project["cloudtrail"].arn}/AWSLogs/${local.account_id}/*"
    ]

    condition {
      test     = "StringEquals"
      variable = "s3:x-amz-acl"
      values   = ["bucket-owner-full-control"]
    }

    condition {
      test     = "StringEquals"
      variable = "aws:SourceArn"
      values   = [local.cloudtrail_arn]
    }
  }
}

# Apply the combined bucket security and delivery policy.
resource "aws_s3_bucket_policy" "cloudtrail" {
  bucket = aws_s3_bucket.project["cloudtrail"].id
  policy = data.aws_iam_policy_document.cloudtrail.json
}

# Enable persistent multi-region audit logging.
resource "aws_cloudtrail" "project" {
  name                          = local.cloudtrail_name
  s3_bucket_name                = aws_s3_bucket.project["cloudtrail"].id
  include_global_service_events = true
  is_multi_region_trail         = true
  enable_logging                = true
  enable_log_file_validation    = true
  is_organization_trail         = false

  event_selector {
    read_write_type           = "All"
    include_management_events = true
  }

  depends_on = [
    aws_s3_bucket_policy.cloudtrail,
    aws_s3_bucket_ownership_controls.project,
    aws_s3_bucket_public_access_block.project,
    aws_s3_bucket_server_side_encryption_configuration.project,
    aws_s3_bucket_versioning.project
  ]
}

# Limit long-term audit log storage consumption.
resource "aws_s3_bucket_lifecycle_configuration" "cloudtrail" {
  bucket = aws_s3_bucket.project["cloudtrail"].id

  depends_on = [
    aws_s3_bucket_versioning.project
  ]

  rule {
    id     = "AuditLogRetention"
    status = "Enabled"

    filter {}

    expiration {
      days = 90
    }

    noncurrent_version_expiration {
      noncurrent_days = 30
    }

    abort_incomplete_multipart_upload {
      days_after_initiation = 7
    }
  }
}
