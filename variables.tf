variable "environment" {
  type        = string
  description = "Environment to deploy."

  validation {
    condition     = contains(["dev", "test", "prod"], var.environment)
    error_message = "The environment must be dev, test, or prod."
  }
}

variable "location" {
  type        = string
  description = "Azure region for the Foundry account and project."
}

variable "model_capacity" {
  type        = number
  description = "GlobalStandard capacity per model deployment in thousands of tokens per minute."
}
