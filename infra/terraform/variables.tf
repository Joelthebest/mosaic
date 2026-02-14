variable "aws_region" {
  description = "AWS region for resource deployment"
  type        = string
  default     = "us-east-1"
}

variable "project" {
  description = "Project tag value"
  type        = string
  default     = "mosaic"
}

variable "environment" {
  description = "Environment name"
  type        = string
  default     = "dev"
}

variable "documents_bucket_name" {
  description = "Globally unique S3 bucket name for uploaded documents"
  type        = string
}

variable "tags" {
  description = "Additional resource tags"
  type        = map(string)
  default     = {}
}

