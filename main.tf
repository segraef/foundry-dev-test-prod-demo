data "azapi_client_config" "current" {}

locals {
  resource_group_name = "rg-p2p-foundry-${var.environment}"
  account_name        = "p2p-foundry-${var.environment}-${substr(sha256(data.azapi_client_config.current.subscription_id), 0, 8)}"
  resource_group_id   = "${data.azapi_client_config.current.subscription_resource_id}/resourceGroups/${local.resource_group_name}"
  tags = {
    environment = var.environment
    purpose     = "p2p-masterclass-demo"
  }
}

module "foundry" {
  source  = "Azure/avm-res-cognitiveservices-account/azurerm"
  version = "0.14.0"

  kind                     = "AIServices"
  location                 = var.location
  name                     = local.account_name
  parent_id                = local.resource_group_id
  sku_name                 = "S0"
  allow_project_management = true
  custom_subdomain_name    = local.account_name
  enable_telemetry         = false
  local_auth_enabled       = false
  ignore_body_changes = {
    cognitiveservices_accounts = ["properties.associatedProjects"]
  }
  managed_identities = {
    system_assigned = true
  }
  public_network_access_enabled = true
  tags                          = local.tags
  cognitive_deployments = {
    chat = {
      name = "chat"
      model = {
        format  = "OpenAI"
        name    = "gpt-4.1"
        version = "2025-04-14"
      }
      scale = {
        type     = "GlobalStandard"
        capacity = var.model_capacity
      }
    }
    gpt-5-6-sol = {
      name = "gpt-5-6-sol"
      model = {
        format  = "OpenAI"
        name    = "gpt-5.6-sol"
        version = "2026-07-09"
      }
      scale = {
        type     = "GlobalStandard"
        capacity = var.model_capacity
      }
    }
  }
}

resource "azapi_resource" "project" {
  type      = "Microsoft.CognitiveServices/accounts/projects@2025-04-01-preview"
  name      = "project-${var.environment}"
  parent_id = module.foundry.resource_id
  location  = var.location
  body = {
    properties = {
      displayName = "P2P ${var.environment}"
      description = "Foundry project for the ${var.environment} demo environment."
    }
  }
  response_export_values = []
  tags                   = merge(local.tags, { masterclass = "episode-6" })

  identity {
    type = "SystemAssigned"
  }

  depends_on = [module.foundry]
}
