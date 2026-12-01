#!/usr/bin/env bash
set -euo pipefail

cd /home/runner
registration_token=$(< /registration/token)
rm /registration/token

./config.sh \
  --url "https://github.com/${GITHUB_REPOSITORY}" \
  --token "$registration_token" \
  --name "aca-$(cat /proc/sys/kernel/random/uuid)" \
  --labels aca-linux \
  --ephemeral \
  --unattended \
  --disableupdate
unset registration_token

exec ./run.sh
