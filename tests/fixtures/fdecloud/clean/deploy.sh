#!/usr/bin/env bash
set -euo pipefail
tofu apply -var "client_secret=${CLIENT_SECRET}"
