module "networking" {
  source = "./modules/networking"

  vpc_id            = var.vpc_id
  public_subnet_ids = var.public_subnet_ids
}

module "alb" {
  source       = "./modules/alb"
  project_name = var.project_name

  vpc_id     = module.networking.vpc_id
  subnet_ids = module.networking.public_subnet_ids
}

module "iam" {
  source = "./modules/iam"
}

module "ecs" {
  source       = "./modules/ecs"
  project_name = var.project_name

  aws_region            = var.aws_region
  image_url             = var.image_url
  target_group_arn      = module.alb.target_group_arn
  execution_role_arn    = module.iam.ecs_execution_role_arn
  task_role_arn         = module.iam.ecs_task_role_arn
  subnet_ids            = module.networking.public_subnet_ids
  ecs_security_group_id = module.alb.ecs_security_group_id
  agent_runtime_arn     = var.agent_runtime_arn

}