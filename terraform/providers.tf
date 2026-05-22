terraform {
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 6.0"
    }
  }

  backend "s3" {
    bucket       = "limonlab-terraform-state"
    key          = "ec2-docker-platform/terraform.tfstate"
    region       = "eu-north-1"
    use_lockfile = true
    encrypt      = true
    profile      = "limonlab"
  }
}

provider "aws" {
  region  = "eu-north-1"
  profile = var.aws_profile
}