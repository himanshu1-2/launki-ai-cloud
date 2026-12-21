variable "aws_region" {
  type    = string
  default = "ap-south-1"
}

variable "project_name" {
  type    = string
  default = "lauki"
}

variable "environment" {
  type    = string
  default = "dev"
}

variable "image_url" {
  description = "ECR Docker image URI for Lauki API"
  type        = string
}

variable "vpc_id" {
  description = "Existing VPC ID"
  type        = string
}

variable "public_subnet_ids" {
  description = "Existing public subnet IDs"
  type        = list(string)
}

variable "agent_runtime_arn" {
  description = "Bedrock AgentCore Runtime ARN"
  type        = string
}
