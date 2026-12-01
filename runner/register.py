import base64
import json
import os
import subprocess
import tempfile
import time
import urllib.request


def encode(value):
    return base64.urlsafe_b64encode(value).rstrip(b"=").decode()


def request(path, token, method="GET"):
    req = urllib.request.Request(
        "https://api.github.com" + path,
        method=method,
        headers={
            "Accept": "application/vnd.github+json",
            "Authorization": "Bearer " + token,
            "User-Agent": "foundry-demo-runner",
            "X-GitHub-Api-Version": "2022-11-28",
        },
    )
    with urllib.request.urlopen(req, timeout=30) as response:
        return json.load(response)


now = int(time.time())
header = encode(b'{"alg":"RS256","typ":"JWT"}')
payload = encode(
    json.dumps(
        {"iat": now - 60, "exp": now + 540, "iss": os.environ["APP_ID"]},
        separators=(",", ":"),
    ).encode()
)
message = f"{header}.{payload}".encode()

with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8") as key:
    key.write(os.environ.pop("APP_KEY"))
    key.flush()
    signature = subprocess.run(
        ["openssl", "dgst", "-sha256", "-sign", key.name],
        input=message,
        stdout=subprocess.PIPE,
        check=True,
    ).stdout

app_token = message.decode() + "." + encode(signature)
installation_token = request(
    f"/app/installations/{os.environ['INSTALLATION_ID']}/access_tokens",
    app_token,
    "POST",
)["token"]
registration_token = request(
    f"/repos/{os.environ['GITHUB_REPOSITORY']}/actions/runners/registration-token",
    installation_token,
    "POST",
)["token"]
os.chown("/registration", 1001, 1001)
os.chmod("/registration", 0o700)
path = "/registration/token"
with open(path, "w", encoding="utf-8") as token_file:
    token_file.write(registration_token)
os.chown(path, 1001, 1001)
os.chmod(path, 0o600)
