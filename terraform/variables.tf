variable "aws_region" {
  type        = string
  description = "AWS region for demo"
  default     = "us-east-1"
}

variable "aws_access_key" {
  type        = string
  description = "Dummy key for plan-only demo"
  default     = "demo"
}

variable "aws_secret_key" {
  type        = string
  description = "Dummy secret for plan-only demo"
  default     = "demo"
}

variable "enable_resources" {
  type        = bool
  description = "Enable resource creation in plan"
  default     = false
}

variable "project_name" {
  type        = string
  description = "Project tag name"
  default     = "aiops-infra-demo"
}
