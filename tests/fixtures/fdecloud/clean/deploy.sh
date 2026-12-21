#!/usr/bin/env bash
set -euo pipefail
export TF_VAR_client_secret="${CLIENT_SECRET}"
tofu apply -var "region=us-east-1" -var "run_id=${RUN_ID}"
