
# Project bucket definitions
locals {
  buckets = {
    evidence   = local.evidence_bucket_name
    test       = local.test_bucket_name
    cloudtrail = local.cloudtrail_bucket_name
  }

  lab_iam_user_arn = "arn:aws:iam::${local.account_id}:user/${var.lab_iam_username}"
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

# Shared project bucket security policy
data "aws_iam_policy_document" "secure_transport" {
  for_each = aws_s3_bucket.project

  # Preserve the existing HTTPS-only security control.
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

  # Override excessive inherited S3 permissions
  # when the designated IAM user accesses project
  # buckets directly.
  statement {
    sid    = "DenyLabUserNonReadAccess"
    effect = "Deny"

    principals {
      type        = "*"
      identifiers = ["*"]
    }

    not_actions = [
      "s3:GetBucketLocation",
      "s3:ListBucket",
      "s3:ListBucketVersions",
      "s3:GetObject",
      "s3:GetObjectVersion"
    ]

    resources = [
      each.value.arn,
      "${each.value.arn}/*"
    ]

    condition {
      test     = "ArnEquals"
      variable = "aws:PrincipalArn"
      values   = [local.lab_iam_user_arn]
    }
  }
}

# Apply shared security policies to evidence and test
# buckets. CloudTrail merges the same security policy
# with its service-specific delivery permissions.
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
