
variable "aws_region" {
  description = "AWS region for project infrastructure."
  type        = string
  default     = "us-east-1"
}

variable "aws_profile" {
  description = "AWS CLI profile used for local provisioning."
  type        = string
  default     = "ccm-provisioner"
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
  default     = "StudentXSec/job-driven-engineering"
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
