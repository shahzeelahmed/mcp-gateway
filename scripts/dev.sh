#!/usr/bin/env bash
# Runs the gateway on localhost with a throwaway key.
set -euo pipefail
cd "$(dirname "$0")/.."
export GATEWAY_ISSUER="${GATEWAY_ISSUER:-http://localhost:8765}"
export GATEWAY_KEYS="${GATEWAY_KEYS:-dev:$(python3 -c 'import base64, secrets; print(base64.urlsafe_b64encode(secrets.token_bytes(32)).decode().rstrip("="))')}"
exec uv run uvicorn mcp_gateway.app:create_app --factory --port "${PORT:-8765}" "$@"
