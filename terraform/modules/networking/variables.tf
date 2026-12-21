variable "vpc_id" {
  description = "Existing AWS VPC ID"
  type        = string
}

variable "public_subnet_ids" {
  description = "Existing public subnet IDs"
  type        = list(string)
}