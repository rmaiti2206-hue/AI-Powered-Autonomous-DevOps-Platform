# AWS infrastructure scaffold

The Terraform directory currently configures the AWS provider and variables. It is not yet a complete EKS stack.

Before applying infrastructure, add VPC/private subnets, EKS, ECR, IAM roles, GitHub OIDC federation, CloudWatch logging, encryption, remote state and state locking. Review `terraform plan`, configure AWS budgets, and understand EKS charges before provisioning.
