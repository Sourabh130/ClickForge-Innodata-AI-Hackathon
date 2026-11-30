#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PATCH_FILE="${SCRIPT_DIR}/reference.patch"

if [ ! -f "${PATCH_FILE}" ]; then
    PATCH_FILE="/solution/reference.patch"
fi

if [ -d "/workspace" ]; then
    cd /workspace
fi

git apply "${PATCH_FILE}"
