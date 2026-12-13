
# Project bucket definitions
locals {
  buckets = {
    evidence   = local.evidence_bucket_name
    test       = local.test_bucket_name
    cloudtrail = local.cloudtrail_bucket_name
  }
}

# Create dedicated S3 buckets
resource "aws_s3_bucket" "project" {
  for_each = local.buckets

  bucket        = each.value
  force_destroy = false

  tags = {
    Name    = each.value
    Purpose = each.key
  }
}

# Disable ACL-based access
resource "aws_s3_bucket_ownership_controls" "project" {
  for_each = aws_s3_bucket.project

  bucket = each.value.id

  rule {
    object_ownership = "BucketOwnerEnforced"
  }
}

# Block all forms of public access
resource "aws_s3_bucket_public_access_block" "project" {
  for_each = aws_s3_bucket.project

  bucket = each.value.id

  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true
}

# Enable server-side encryption
resource "aws_s3_bucket_server_side_encryption_configuration" "project" {
  for_each = aws_s3_bucket.project

  bucket = each.value.id

  rule {
    apply_server_side_encryption_by_default {
      sse_algorithm = "AES256"
    }
  }
}

# Enable bucket versioning
resource "aws_s3_bucket_versioning" "project" {
  for_each = aws_s3_bucket.project

  bucket = each.value.id

  versioning_configuration {
    status = "Enabled"
  }
}

# Deny requests using unencrypted HTTP
data "aws_iam_policy_document" "secure_transport" {
  for_each = aws_s3_bucket.project

  statement {
    sid    = "DenyInsecureTransport"
    effect = "Deny"

    principals {
      type        = "*"
      identifiers = ["*"]
    }

    actions = ["s3:*"]

    resources = [
      each.value.arn,
      "${each.value.arn}/*"
    ]

    condition {
      test     = "Bool"
      variable = "aws:SecureTransport"
      values   = ["false"]
    }
  }
}

# Apply HTTPS-only policies to evidence and test buckets.
# The CloudTrail bucket policy will be defined separately.
resource "aws_s3_bucket_policy" "secure_transport" {
  for_each = {
    for key, bucket in aws_s3_bucket.project :
    key => bucket if key != "cloudtrail"
  }

  bucket = each.value.id
  policy = data.aws_iam_policy_document.secure_transport[each.key].json
}

# Manage evidence storage retention
resource "aws_s3_bucket_lifecycle_configuration" "evidence" {
  bucket = aws_s3_bucket.project["evidence"].id

  depends_on = [
    aws_s3_bucket_versioning.project
  ]

  rule {
    id     = "EvidenceRetention"
    status = "Enabled"

    filter {}

    expiration {
      days = var.evidence_retention_days
    }

    noncurrent_version_expiration {
      noncurrent_days = 30
    }

    abort_incomplete_multipart_upload {
      days_after_initiation = 7
    }
  }
}
