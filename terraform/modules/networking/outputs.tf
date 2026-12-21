output "vpc_id" {
  value = data.aws_vpc.existing.id
}

output "public_subnet_ids" {
  value = [
    for subnet in data.aws_subnet.public : subnet.id
  ]
}