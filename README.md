# Path to Production for Agents: Episode 6

**Rebuilding Production from Code** is Episode 6 of the
[Path to Production for Agents masterclass](https://www.youtube.com/playlist?list=PLL0pPEqWIIfo),
in partnership with the AI Landing Zones (AILZ) and Azure Verified Modules (AVM) teams.

The demo uses Terraform and an Azure Verified Module to deploy Microsoft Foundry
to three resource groups: dev, test and prod. Each environment has a Foundry
account, project and GPT-4.1 deployment.

![GitHub Actions runs Terraform on an ephemeral Azure Container Apps runner, with private state and separate dev, test and prod Foundry resources.](architecture.svg)

## Workflow

1. Open a pull request from a feature branch to `main`. Each commit starts a
   Terraform plan for dev, test and prod. Fork pull requests are excluded.
2. Merge the pull request. The workflow deploys dev, then test, then prod.
   There is no separate production approval.

The workflow uses separate Azure identities and state for each environment.
Pull request plans use read-only identities and do not lock state, so they can
become stale. Each deployment creates a fresh, locked plan.

## Try it yourself

See [setup](SETUP.md) to use your own Azure subscription and GitHub repository.
Foundry endpoints are public; Terraform state is private. Azure resources and
model usage incur charges. This is a demo, not a production security baseline.
