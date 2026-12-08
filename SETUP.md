# Deploy your own demo

Use your own GitHub repository and Azure subscription. Never commit credentials,
private keys, Terraform state or plan files.

## Azure

1. Select an Azure region with GlobalStandard quota for GPT-4.1 and GPT-5.6 Sol.
   Update the three files in `environments/` if needed. Capacity is measured
   in thousands of tokens per minute per model deployment.
2. Create resource groups named `rg-p2p-foundry-dev`, `rg-p2p-foundry-test` and
   `rg-p2p-foundry-prod` in that region. The module does not create them.
3. Create a state storage account and private blob containers named `dev`, `test`
   and `prod`. Set up a private blob endpoint and DNS for the runner network.
   The module does not manage this infrastructure.
4. Create an Azure Container Apps environment with a delegated subnet and
   outbound access to GitHub, Azure and the Terraform Registry. The environment
   must be able to resolve and reach the state account's private endpoint.

## GitHub and Azure identity

Create GitHub environments `dev`, `test`, `prod`, `plan-dev`, `plan-test` and
`plan-prod`. Restrict the three deployment environments to `main`.
In **Settings > Environments**, enable **Required reviewers** for `dev` and
`prod`. Disable administrator bypass for `prod` so approval cannot be
skipped. Leave `test` and all three `plan-*` environments without required
reviewers so planning and Test apply can run automatically.

For each environment, configure these GitHub environment secrets:
`AZURE_CLIENT_ID`, `AZURE_TENANT_ID` and `AZURE_SUBSCRIPTION_ID`. These are
identifiers, not client passwords. Create Azure federated credentials matching
the exact GitHub OIDC subject for each environment and use separate identities
for planning and deployment. See [GitHub's Azure OIDC guide](https://docs.github.com/en/actions/how-tos/secure-your-work/security-harden-deployments/oidc-in-azure).
Grant plan identities read access to their resource group and **Storage Blob
Data Reader** on their state container. Grant deployment identities the required
resource group deployment permissions and **Storage Blob Data Contributor** on
their state container.

Set environment variables `STATE_RESOURCE_GROUP`, `STATE_STORAGE_ACCOUNT` and
`STATE_CONTAINER` in each of the six GitHub environments. Pair `plan-dev` with
`dev`, and likewise for test and prod.

For a **new deployment only**, after checking that no existing Foundry resources
need to be imported, set `ALLOW_NEW_DEPLOYMENT` to `true` in all six
environments. Remove it after the first successful deployment. For existing
resources, migrate or import their state instead.

### Rebuild the demo Prod account after deletion

Keep the Prod resource group and the private Terraform state storage. If Azure
still lists the account under **Manage deleted resources**, recover it there
to keep the account, or purge it there only if you intend to permanently
discard it and demonstrate a rebuild. The workflow does not purge accounts.
See [Recover or purge Foundry resources](https://learn.microsoft.com/azure/ai-services/recover-purge-resources).

If you recovered the account but Terraform no longer tracks it, import the
account and any recovered child resources before running a normal deployment.
If the account was purged or the retention period expired, start a **new**
**Foundry environments** run on `main` with **Allow Prod rebuild** selected. Do not
rerun the old workflow attempt. Dev, Test, and Prod plan in parallel. Review
the Prod plan, then approve its apply. Only that manual run can rebuild an account
missing from the `prod` state container. Terraform creates the account, project,
and model deployments from code; it does not restore purged data.

## Runner

Create and install a GitHub App on your repository with webhooks disabled and
repository permissions Actions: read, Administration: read and write, and
Metadata: read. Generate a private key and store it outside the repository.
The app's administrative permission makes it sensitive: restrict who can change
workflows and repository branches. Do not run untrusted pull requests on the
runner.

After authenticating Azure CLI to the target tenant, configure the job:

```sh
python3 runner/deploy.py \
  --subscription YOUR_SUBSCRIPTION_ID \
  --resource-group YOUR_RUNNER_RESOURCE_GROUP \
  --environment YOUR_CONTAINER_APPS_ENVIRONMENT \
  --location YOUR_AZURE_REGION \
  --repository YOUR_GITHUB_OWNER/YOUR_REPOSITORY \
  --app-id YOUR_APP_ID \
  --installation-id YOUR_INSTALLATION_ID \
  --private-key /secure/path/to/github-app.pem
```

The private key is stored as a Container Apps job secret for the autoscaler and
registration init container. Restrict Azure access to the job and rotate the
key if exposed. Terraform uses separate OIDC identities, not this key.

Open a pull request from a branch in your repository to run all three plans.
After reviewing the plans, merge to `main` to run three parallel deployment
previews. Once all plans finish, review any Dev and Prod changes and approve
the corresponding applies.
Test applies without approval. Each apply creates a fresh locked plan and
applies only if it matches the preview. A no-change preview skips approval and
apply. Fork pull requests do not run plans.
