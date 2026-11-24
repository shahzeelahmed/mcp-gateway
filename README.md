# mcp-gateway

One MCP address for ChatGPT and Claude that forwards each user to their own Frappe site. It stores nothing: the site's token is locked inside the gateway's own token, which only the gateway can open.

Each Frappe app is served at its own path, such as `/crm/mcp`, with its own scope and tools.

## Run

```bash
uv sync
export GATEWAY_ISSUER=http://localhost:8000
export GATEWAY_KEYS="k1:$(python3 -c 'import base64, secrets; print(base64.urlsafe_b64encode(secrets.token_bytes(32)).decode().rstrip("="))')"
uv run uvicorn mcp_gateway.app:create_app --factory
```

## Settings

| Variable | Required | Meaning |
| --- | --- | --- |
| `GATEWAY_ISSUER` | Yes | Public origin, such as `https://connect.frappe.cloud`. https except on localhost. |
| `GATEWAY_KEYS` | Yes | `kid:key,kid:key`, newest first. Each key is 32 random bytes, base64url. Keep the previous key while its tokens are alive. |
| `GATEWAY_OPENAI_CHALLENGE` | No | Token served at `/.well-known/openai-apps-challenge` |
| `GATEWAY_DOCS_URL`, `GATEWAY_PRIVACY_URL`, `GATEWAY_TERMS_URL` | No | Links in the protected resource metadata |

## Test

```bash
uv run pytest
uv run ruff check . && uv run ruff format --check .
```
