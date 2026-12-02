from urllib.parse import urlsplit

import httpx
import pytest
from starlette.testclient import TestClient
from test_oauth import ISSUER, SITE, FakeSite, authorize_params, consent_token, public, query, registered

from mcp_gateway.app import create_app
from mcp_gateway.config import Settings
from mcp_gateway.sites import AUTHORIZE_PATH

CENTRAL = "https://cloud.example.com"


def make_client(central_url=CENTRAL):
	settings = Settings(issuer=ISSUER, keys={"k1": b"k" * 32}, current_key="k1", central_url=central_url)
	http = httpx.AsyncClient(transport=httpx.MockTransport(FakeSite()))
	return TestClient(
		create_app(settings, http=http, resolver=public), base_url=ISSUER, follow_redirects=False
	)


@pytest.fixture
def client():
	return make_client()


def to_frappe_cloud(client):
	page = client.get("/authorize", params=authorize_params(registered(client)))
	return client.post("/authorize", data={"consent": consent_token(page), "action": "frappe_cloud"})


def test_button_shows_only_when_frappe_cloud_is_set_up(client):
	params = authorize_params(registered(client))
	assert "value='frappe_cloud'" in client.get("/authorize", params=params).text
	other = make_client(central_url=None)
	assert (
		"value='frappe_cloud'" not in other.get("/authorize", params=authorize_params(registered(other))).text
	)


def test_frappe_cloud_sign_in_carries_the_way_back(client):
	response = to_frappe_cloud(client)
	location = urlsplit(response.headers["location"])
	sent = query(response)
	assert f"{location.scheme}://{location.netloc}{location.path}" == f"{CENTRAL}/dashboard/onboarding/site"
	assert sent["product"] == "crm"
	assert sent["utm_source"] == "claude"
	assert sent["return_to"].startswith(f"{ISSUER}/connect/return?flow=")


@pytest.mark.parametrize(
	("name", "redirect", "source"),
	[
		("ChatGPT", "https://chatgpt.com/connector_platform_oauth_redirect", "chatgpt"),
		("My connector", "https://chatgpt.com/connector_platform_oauth_redirect", "chatgpt"),
		("Claude", "https://claude.ai/api/mcp/auth_callback", "claude"),
		("Cursor", "http://127.0.0.1:8976/callback", "mcp"),
	],
)
def test_utm_source_names_the_ai_app(client, name, redirect, source):
	client_id = client.post("/register", json={"client_name": name, "redirect_uris": [redirect]}).json()[
		"client_id"
	]
	page = client.get("/authorize", params=authorize_params(client_id, redirect_uri=redirect))
	response = client.post("/authorize", data={"consent": consent_token(page), "action": "frappe_cloud"})
	assert query(response)["utm_source"] == source


def test_return_with_the_site_continues_to_its_sign_in(client):
	return_to = query(to_frappe_cloud(client))["return_to"]
	response = client.get(f"{return_to}&site={SITE}")
	location = urlsplit(response.headers["location"])
	assert (location.hostname, location.path) == (SITE, AUTHORIZE_PATH)


def test_return_needs_the_matching_flow_value(client):
	to_frappe_cloud(client)
	assert client.get(f"/connect/return?flow=forged&site={SITE}").status_code == 400


def test_return_from_another_browser_is_refused(client):
	return_to = query(to_frappe_cloud(client))["return_to"]
	assert make_client().get(f"{return_to}&site={SITE}").status_code == 400


def test_return_with_a_site_outside_frappe_cloud_is_refused(client):
	return_to = query(to_frappe_cloud(client))["return_to"]
	assert client.get(f"{return_to}&site=evil.example.com").status_code == 400


def test_site_address_is_behind_a_link_until_it_needs_fixing(client):
	page = client.get("/authorize", params=authorize_params(registered(client)))
	assert "<details>" in page.text
	refused = client.post(
		"/authorize", data={"consent": consent_token(page), "site": "example.com", "action": "allow"}
	)
	assert "<details open>" in refused.text
