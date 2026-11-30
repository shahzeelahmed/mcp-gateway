import base64

from mcp_gateway.routing import is_app_path, is_gateway_path, settings_from_site_config

KEY = base64.urlsafe_b64encode(b"k" * 32).decode().rstrip("=")


def test_gateway_paths():
	for path in ("/authorize", "token", "/site/callback", "/crm/mcp", "crm/oauth-protected-resource/"):
		assert is_gateway_path(path)
	for path in ("/app", "/api/method/ping", "/crm", "/insights/mcp", "/crm/mcp/x", "/login"):
		assert not is_gateway_path(path)


def test_only_known_apps_get_bearer_tokens_through():
	assert is_app_path("/crm/mcp")
	assert not is_app_path("/authorize")


def test_settings_default_the_issuer_to_the_site():
	settings = settings_from_site_config({"mcp_gateway_keys": f"k1:{KEY}"}, "https://mcp.bom.frappe.cloud")
	assert settings.issuer == "https://mcp.bom.frappe.cloud"
	assert settings.site_domains == ("frappe.cloud",)
	assert settings.central_url is None
