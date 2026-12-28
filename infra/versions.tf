terraform {
  required_version = ">= 1.10"

  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 6.0"
    }
    archive = {
      source  = "hashicorp/archive"
      version = "~> 2.7"
    }
  }

  # Bucket and region are passed in by the pipeline with -backend-config.
  backend "s3" {
    key          = "infra.tfstate"
    use_lockfile = true
  }
}

provider "aws" {
  region = var.region
}
