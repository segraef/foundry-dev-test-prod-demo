import argparse
import json
import subprocess
import urllib.error
import urllib.request
from pathlib import Path


parser = argparse.ArgumentParser(description="Configure the ACA runner job.")
parser.add_argument("--subscription", required=True)
parser.add_argument("--resource-group", required=True)
parser.add_argument("--environment", required=True)
parser.add_argument("--app-id", required=True)
parser.add_argument("--installation-id", required=True)
parser.add_argument("--private-key", required=True, type=Path)
parser.add_argument("--repository", required=True, help="GitHub repository in owner/name form.")
parser.add_argument("--location", required=True, help="Azure region of the Container Apps environment.")
args = parser.parse_args()

root = Path(__file__).resolve().parent
parts = args.repository.split("/")
if len(parts) != 2 or not all(parts):
    parser.error("--repository must be in owner/name form")
owner, repository_name = parts
repository = args.repository
resource_group_id = (
    f"/subscriptions/{args.subscription}/resourceGroups/{args.resource_group}"
)
environment_id = (
    resource_group_id
    + f"/providers/Microsoft.App/managedEnvironments/{args.environment}"
)
job_id = resource_group_id + "/providers/Microsoft.App/jobs/caj-p2p-runner"
app_key = args.private_key.read_text(encoding="utf-8")
configuration = {
    "location": args.location,
    "properties": {
        "environmentId": environment_id,
        "workloadProfileName": "Consumption",
        "configuration": {
            "triggerType": "Event",
            "replicaTimeout": 1800,
            "replicaRetryLimit": 0,
            "secrets": [{"name": "github-app-key", "value": app_key}],
            "eventTriggerConfig": {
                "parallelism": 1,
                "replicaCompletionCount": 1,
                "scale": {
                    "minExecutions": 0,
                    "maxExecutions": 3,
                    "pollingInterval": 30,
                    "rules": [
                        {
                            "name": "github-runner",
                            "type": "github-runner",
                            "metadata": {
                                "owner": owner,
                                "runnerScope": "repo",
                                "repos": repository_name,
                                "labels": "aca-linux",
                                "enableEtags": "true",
                                "targetWorkflowQueueLength": "1",
                                "applicationID": args.app_id,
                                "installationID": args.installation_id,
                            },
                            "auth": [
                                {
                                    "triggerParameter": "appKey",
                                    "secretRef": "github-app-key",
                                }
                            ],
                        }
                    ],
                },
            },
        },
        "template": {
            "initContainers": [
                {
                    "name": "register",
                    "image": "mcr.microsoft.com/azure-cli:2.86.0",
                    "command": ["python3", "-c", (root / "register.py").read_text()],
                    "env": [
                        {"name": "APP_ID", "value": args.app_id},
                        {"name": "INSTALLATION_ID", "value": args.installation_id},
                        {"name": "GITHUB_REPOSITORY", "value": repository},
                        {"name": "APP_KEY", "secretRef": "github-app-key"},
                    ],
                    "resources": {"cpu": 0.5, "memory": "1Gi"},
                    "volumeMounts": [
                        {"volumeName": "registration", "mountPath": "/registration"}
                    ],
                }
            ],
            "containers": [
                {
                    "name": "runner",
                    "image": (
                        "ghcr.io/actions/actions-runner:2.338.2"
                        "@sha256:6d0b2d80d80f143f77dcb676e50920100bbb547e39e883454d57f45ab8c31300"
                    ),
                    "command": ["bash", "-c", (root / "start.sh").read_text()],
                    "env": [
                        {"name": "GITHUB_REPOSITORY", "value": repository},
                        {"name": "ACTIONS_RUNNER_PRINT_LOG_TO_STDOUT", "value": "0"},
                    ],
                    "resources": {"cpu": 1, "memory": "2Gi"},
                    "volumeMounts": [
                        {"volumeName": "registration", "mountPath": "/registration"}
                    ],
                }
            ],
            "volumes": [{"name": "registration", "storageType": "EmptyDir"}],
        },
    },
}

access_token = subprocess.run(
    [
        "az",
        "account",
        "get-access-token",
        "--subscription",
        args.subscription,
        "--resource",
        "https://management.azure.com/",
        "--query",
        "accessToken",
        "-o",
        "tsv",
    ],
    check=True,
    text=True,
    stdout=subprocess.PIPE,
).stdout.strip()
request = urllib.request.Request(
    f"https://management.azure.com{job_id}?api-version=2025-01-01",
    data=json.dumps(configuration).encode(),
    headers={
        "Authorization": "Bearer " + access_token,
        "Content-Type": "application/json",
    },
    method="PUT",
)
try:
    with urllib.request.urlopen(request, timeout=120) as response:
        print(f"Runner job deployment accepted: HTTP {response.status}")
except urllib.error.HTTPError as error:
    raise SystemExit(f"Runner job deployment failed: HTTP {error.code}")
