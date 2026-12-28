variable "region" {
  type    = string
  default = "ap-south-1"
}

variable "project" {
  type        = string
  description = "Prefix for every resource name. Must match bootstrap/main.tf."
  default     = "cloud-resume"
}
