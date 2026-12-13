
# Construct the immutable GitHub OIDC subject.
locals {
  github_owner_name = split("/", var.github_repository)[0]
  github_repo_name  = split("/", var.github_repository)[1]

  github_oidc_subject = "repo:${local.github_owner_name}@${var.github_owner_id}/${local.github_repo_name}@${var.github_repository_id}:ref:refs/heads/${var.github_branch}"
}

# GitHub Actions OIDC identity provider.
resource "aws_iam_openid_connect_provider" "github" {
  url = "https://token.actions.githubusercontent.com"

  client_id_list = [
    "sts.amazonaws.com"
  ]
}

# Restrict authentication to the immutable repository identity and branch.
data "aws_iam_policy_document" "github_trust" {
  statement {
    sid     = "AllowGitHubActions"
    effect  = "Allow"
    actions = ["sts:AssumeRoleWithWebIdentity"]

    principals {
      type = "Federated"
      identifiers = [
        aws_iam_openid_connect_provider.github.arn
      ]
    }

    condition {
      test     = "StringEquals"
      variable = "token.actions.githubusercontent.com:sub"
      values   = [local.github_oidc_subject]
    }

    condition {
      test     = "StringEquals"
      variable = "token.actions.githubusercontent.com:aud"
      values   = ["sts.amazonaws.com"]
    }
  }
}

# Monitoring workload identity with an independent permissions boundary.
resource "aws_iam_role" "monitor" {
  name                 = local.monitoring_role_name
  description          = "Automated AWS security control monitoring and evidence collection."
  assume_role_policy   = data.aws_iam_policy_document.github_trust.json
  max_session_duration = 3600
  permissions_boundary = local.monitoring_boundary_arn
}

# Least-privilege monitoring and evidence collection permissions.
data "aws_iam_policy_document" "monitor" {
  statement {
    sid    = "IAMControlEvaluation"
    effect = "Allow"

    actions = [
      "iam:GetAccountSummary",
      "iam:GetAccountPasswordPolicy"
    ]

    resources = ["*"]
  }

  statement {
    sid    = "CloudTrailDiscovery"
    effect = "Allow"

    actions = [
      "cloudtrail:DescribeTrails"
    ]

    resources = ["*"]
  }

  statement {
    sid    = "CloudTrailControlEvaluation"
    effect = "Allow"

    actions = [
      "cloudtrail:GetTrailStatus",
      "cloudtrail:GetEventSelectors"
    ]

    resources = [
      aws_cloudtrail.project.arn
    ]
  }

  statement {
    sid    = "RegionalControlEvaluation"
    effect = "Allow"

    actions = [
      "ec2:GetEbsEncryptionByDefault",
      "ec2:DescribeSecurityGroups",
      "ec2:DescribeSecurityGroupRules"
    ]

    resources = ["*"]

    condition {
      test     = "StringEquals"
      variable = "aws:RequestedRegion"
      values   = [var.aws_region]
    }
  }

  statement {
    sid    = "S3ControlEvaluation"
    effect = "Allow"

    actions = [
      "s3:GetBucketPublicAccessBlock",
      "s3:GetEncryptionConfiguration",
      "s3:GetBucketVersioning",
      "s3:GetBucketPolicy",
      "s3:GetBucketLocation"
    ]

    resources = [
      aws_s3_bucket.project["evidence"].arn,
      aws_s3_bucket.project["test"].arn,
      aws_s3_bucket.project["cloudtrail"].arn
    ]
  }

  statement {
    sid    = "WriteComplianceEvidence"
    effect = "Allow"

    actions = [
      "s3:PutObject"
    ]

    resources = [
      "${aws_s3_bucket.project["evidence"].arn}/runs/*"
    ]
  }
}

# Attach the monitoring permissions to the workload identity.
resource "aws_iam_role_policy" "monitor" {
  name   = "CCM-MonitoringPolicy"
  role   = aws_iam_role.monitor.id
  policy = data.aws_iam_policy_document.monitor.json
}
