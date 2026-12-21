
variable "project_name" {
  type = string
}

variable "aws_region" {
  type = string
}

variable "image_url" {
  type = string
}

variable "target_group_arn" {
  type = string
}

variable "execution_role_arn" {
  type = string
}

variable "task_role_arn" {
  type = string
}

variable "subnet_ids" {
  description = "Existing subnet IDs for ECS tasks"
  type        = list(string)
}

variable "ecs_security_group_id" {
  type = string
}

variable "agent_runtime_arn" {
  description = "Bedrock AgentCore Runtime ARN"
  type        = string
}


