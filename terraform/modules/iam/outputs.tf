output "ecs_execution_role_arn" {
  value = data.aws_iam_role.ecs_execution_role.arn
}

output "ecs_task_role_arn" {
  value = data.aws_iam_role.ecs_task_role.arn
}