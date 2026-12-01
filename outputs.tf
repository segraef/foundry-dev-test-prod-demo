output "foundry_resource_id" {
  description = "Resource ID of the Foundry account."
  value       = module.foundry.resource_id
}

output "foundry_endpoint" {
  description = "Endpoint of the Foundry account."
  value       = module.foundry.endpoint
}

output "project_id" {
  description = "Resource ID of the Foundry project."
  value       = azapi_resource.project.id
}
