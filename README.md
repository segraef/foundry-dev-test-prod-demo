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
GitHub-hosted runners cannot access the backend. Before enabling workflows,
arrange approved private connectivity, change `runs-on` to a suitable runner,
and migrate each workspace's state to its corresponding container. Do not initialize
an empty remote state and apply against the existing resources. The workflow
checks that the account is present in state before planning or applying.

## GitHub deployment

Once private backend connectivity and state migration are complete, run the
**Terraform deployment** workflow from `main`, selecting an environment and
either `plan` or `apply`. An apply uses the plan created in the same run.
GitHub environment protection rules must be configured separately for approval
and to prevent self-review; the workflow alone does not enforce promotion or
approval. Do not treat the `prod` label as a production-ready security design.

Each GitHub environment requires `AZURE_CLIENT_ID`, `AZURE_TENANT_ID` and
`AZURE_SUBSCRIPTION_ID` secrets, and `STATE_RESOURCE_GROUP`,
`STATE_STORAGE_ACCOUNT` and `STATE_CONTAINER` variables. OIDC avoids
long-lived client secrets. The Azure identity needs Contributor on its resource
group and Storage Blob Data Contributor on its own state container.

For local use before migration, authenticate to the intended subscription, set
`ARM_SUBSCRIPTION_ID` and `ARM_TENANT_ID`, and use the preserved
`.local-deployment/` directory. Select the corresponding Terraform workspace and
use `-var-file=../environments/dev.tfvars` (or `test` or `prod` respectively).
That directory is machine-local and is not included in this repository. Never
commit state or saved plans.

Destroying the Terraform configuration removes the account, project and model,
but not the pre-created resource groups, state storage or GitHub identities.
Remove those separately when the demo is no longer needed.
