# Path to Production for Agents: Episode 6

**Rebuilding Production from Code** is Episode 6 of the
[Path to Production for Agents masterclass](https://www.youtube.com/playlist?list=PLL0pPEqWIIfo),
in partnership with the AI Landing Zones (AILZ) and Azure Verified Modules (AVM) teams.

The demo uses Terraform and an Azure Verified Module to deploy Microsoft Foundry
to three resource groups: dev, test and prod. Each environment has a Foundry
account, project and model deployment.

![After a pull request merges, Dev, Test, and Prod plan in parallel. Dev and Prod require apply approval; Test applies automatically.](architecture.svg)

## Workflow

The same **Foundry environments** workflow runs for pull requests and deployments.

1. Open a pull request from a feature branch to `main`. Terraform and workflow
   changes run plans for dev, test and prod. Docs-only changes skip all three
   plans without blocking the required checks. Fork pull requests are excluded.
2. Merge the pull request. Dev, Test, and Prod run read-only deployment plans
   in parallel. After all plans finish, applies with changes run independently:
   Test applies automatically, while Dev and Prod wait for **Review deployments**
   in the Actions run. A no-change plan skips apply and approval.

Automatic deployments run only when a push to `main` changes Terraform
configuration, variable files, or the provider lock file. You can still run the
workflow manually from `main`.

The workflow uses separate Azure identities and state for each environment.
Pull request plans and deployment previews use read-only identities and do not
lock state. Each apply job creates a fresh, locked plan and fails without
applying if it differs from the preview. Start a new workflow run if that happens.

## Try it yourself

See [setup](SETUP.md) to use your own Azure subscription and GitHub repository.
Foundry endpoints are public; Terraform state is private. Azure resources and
model usage incur charges. This is a demo, not a production security baseline.
