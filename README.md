# Rebuilding Foundry from code

Deploy one Foundry account, project and GPT-4.1 GlobalStandard deployment in
each of the dev, test and prod resource groups using the same pinned Azure
Verified Module. Each environment has its own inputs, GitHub environment,
federated identity and state container. The resource groups and state storage
are pre-created so the GitHub identities need no subscription-wide Contributor
permission. Deleting a resource group also deletes its scoped role assignments;
recreate both before deploying it again.

The demo uses public endpoints, disables local authentication, and allocates
50,000 tokens per minute of GPT-4.1 quota per environment. Model use incurs
charges. This is a demo, not a production security baseline. The pinned module
currently requires an AzureRM provider configuration even though the resources
in this scenario use AzAPI.

## Current demo status

The three environments have been deployed. Their Terraform states currently
exist only on the deploying machine in the ignored `.local-deployment/`
directory, using separate `dev`, `test` and `prod` workspaces. Preserve and
secure that directory: it contains the only current Terraform state.

Subscription policy disables public access to the state storage account.
GitHub-hosted runners cannot access the backend. Arrange approved private
connectivity, change `runs-on` in `.github/workflows/terraform-stage.yml` to a
suitable runner, and migrate each workspace's state to its corresponding
container. Until then, workflow runs fail during initialization. Do not
initialize an empty remote state and apply against the existing resources. The
workflow checks that the account is present in state before planning or applying.

## GitHub deployment

Open a pull request from a feature branch in this repository to `main`. Every
new pull request commit starts a Terraform plan for dev, test and prod in
parallel. Fork pull requests are excluded because they cannot safely access the
Azure identities and state.

After a merge to `main`, the workflow plans and applies dev, then test, then
prod. Each stage waits for the preceding stage to succeed and applies its own
fresh plan. There is no separate production approval. A manual run on `main`
also deploys all three stages. Do not treat the `prod` label as a
production-ready security design.

Each GitHub environment requires `AZURE_CLIENT_ID`, `AZURE_TENANT_ID` and
`AZURE_SUBSCRIPTION_ID` secrets, and `STATE_RESOURCE_GROUP`,
`STATE_STORAGE_ACCOUNT` and `STATE_CONTAINER` variables. OIDC avoids
long-lived client secrets. The `dev`, `test` and `prod` deployment identities
need Contributor on their respective resource groups and Storage Blob Data
Contributor on their own state containers. Separate `plan-dev`, `plan-test` and
`plan-prod` identities need Reader on their respective resource groups and
Storage Blob Data Reader on their own state containers.

PR plans run without Terraform state locking because their identities cannot
write to state. GitHub queues up to 100 pending plan and deployment jobs per
environment in this repository, but cannot serialize external Terraform runs.
A PR plan can
therefore become stale; the deployment always creates a fresh locked plan.
Anyone able to modify and run an internal PR workflow can read the corresponding
state and resource metadata. Do not grant repository write access to untrusted
contributors.

For local use before migration, authenticate to the intended subscription, set
`ARM_SUBSCRIPTION_ID` and `ARM_TENANT_ID`, and use the preserved
`.local-deployment/` directory. Select the corresponding Terraform workspace and
use `-var-file=../environments/dev.tfvars` (or `test` or `prod` respectively).
That directory is machine-local and is not included in this repository. Never
commit state or saved plans.

Destroying the Terraform configuration removes the account, project and model,
but not the pre-created resource groups, state storage or GitHub identities.
Remove those separately when the demo is no longer needed.
