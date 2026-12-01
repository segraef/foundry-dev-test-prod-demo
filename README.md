# Path to Production for Agents: Episode 6

This repository supports **Rebuilding Production from Code**, Episode 6 of
[Path to Production for Agents](https://www.youtube.com/playlist?list=PLL0pPEqWIIfo).

The demo uses Terraform and an Azure Verified Module to deploy Microsoft Foundry
to three resource groups: dev, test and prod. Each environment has a Foundry
account, project and GPT-4.1 deployment.

## Workflow

1. Open a pull request from a feature branch to `main`. Each commit starts a
   Terraform plan for dev, test and prod. Fork pull requests are excluded.
2. Merge the pull request. The workflow deploys dev, then test, then prod.
   There is no separate production approval.

The workflow uses separate Azure identities and state for each environment.
Pull request plans use read-only identities and do not lock state, so they can
become stale. Each deployment creates a fresh, locked plan.

## Current status

The three environments are deployed. Their state is currently stored locally in
the ignored `.local-deployment/` directory on the deploying machine. Keep this
directory safe; it is not included in the repository.

GitHub workflows cannot yet access the state account because subscription
policy disables its public endpoint. To run them, arrange approved private
connectivity and a suitable runner, update the runner in
`.github/workflows/terraform-stage.yml`, and migrate each local state to its
matching container. Do not apply against empty state.

This is a demo, not a production security baseline. Foundry endpoints are
public, local authentication is disabled, and model usage incurs charges.
Terraform does not manage the pre-created resource groups or state storage.
