variable "aws_region" {
  description = "AWS region for project infrastructure."
  type        = string
  default     = "us-east-1"
}

variable "project_name" {
  description = "Project identifier used in resource naming."
  type        = string
  default     = "aws-ccm"
}

variable "environment" {
  description = "Deployment environment."
  type        = string
  default     = "lab"
}

variable "github_repository" {
  description = "GitHub repository authorized for OIDC federation."
  type        = string
  nullable    = false

  validation {
    condition = can(regex(
      "^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$",
      var.github_repository
    ))
    error_message = "GitHub repository must use owner/repository format."
  }
}

variable "github_owner_id" {
  description = "Immutable GitHub repository owner ID."
  type        = string
  nullable    = false

  validation {
    condition     = can(regex("^[0-9]+$", var.github_owner_id))
    error_message = "GitHub owner ID must contain only digits."
  }
}

variable "github_repository_id" {
  description = "Immutable GitHub repository ID."
  type        = string
  nullable    = false

  validation {
    condition     = can(regex("^[0-9]+$", var.github_repository_id))
    error_message = "GitHub repository ID must contain only digits."
  }
}

variable "github_branch" {
  description = "GitHub branch authorized to assume the monitoring role."
  type        = string
  default     = "main"
}

variable "evidence_retention_days" {
  description = "Number of days to retain current compliance evidence."
  type        = number
  default     = 90
}

variable "lab_iam_username" {
  description = "IAM user restricted to read-only access on project buckets."
  type        = string
  nullable    = false

  validation {
    condition = can(regex(
      "^[A-Za-z0-9_+=,.@-]{1,64}$",
      var.lab_iam_username
    ))
    error_message = "A valid IAM username is required."
  }
}