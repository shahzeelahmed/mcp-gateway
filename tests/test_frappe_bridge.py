import importlib.util
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import pytest


class Answered(Exception):
	def __init__(self, response):
		self.response = response


@pytest.fixture
def bridge():
	frappe = SimpleNamespace(whitelist=lambda **kwargs: lambda function: function)
	path = Path(__file__).parents[1] / "mcp_gateway" / "frappe_bridge.py"
	spec = importlib.util.spec_from_file_location("gateway_bridge_test", path)
	module = importlib.util.module_from_spec(spec)
	modules = {
		"frappe": frappe,
		"frappe.utils": SimpleNamespace(get_url=lambda: ""),
		"werkzeug.wrappers": SimpleNamespace(Response=object),
		"werkzeug.exceptions": SimpleNamespace(HTTPException=Answered),
	}
	with patch.dict("sys.modules", modules):
		spec.loader.exec_module(module)
	return module


@pytest.mark.parametrize("path", ["/crm/mcp", "/crm/oauth-protected-resource"])
def test_renderer_preserves_gateway_path_after_crm_spa_resolution(bridge, monkeypatch, path):
	bridge.frappe.request = SimpleNamespace(path=path)
	monkeypatch.setattr(bridge, "forward", lambda forwarded: forwarded)
	renderer = bridge.GatewayPage("crm")
	assert renderer.can_render()
	assert renderer.render() == path


@pytest.mark.parametrize("path", ["/crm", "/crm/leads", "/desk", "/api/method/ping"])
def test_renderer_leaves_other_requests_to_frappe(bridge, path):
	bridge.frappe.request = SimpleNamespace(path=path)
	assert not bridge.GatewayPage("crm").can_render()


def test_openai_challenge_is_answered_before_frappe_handles_well_known(bridge, monkeypatch):
	bridge.frappe.request = SimpleNamespace(method="GET", path="/.well-known/openai-apps-challenge")
	monkeypatch.setattr(bridge, "forward", lambda forwarded: f"gateway:{forwarded}")
	with pytest.raises(Answered) as answered:
		bridge.serve_openai_challenge()
	assert answered.value.response == "gateway:/.well-known/openai-apps-challenge"


@pytest.mark.parametrize(
	("method", "path"),
	[
		("GET", "/.well-known/oauth-authorization-server"),
		("GET", "/crm"),
		("POST", "/.well-known/openai-apps-challenge"),
	],
)
def test_other_requests_pass_the_challenge_hook(bridge, method, path):
	bridge.frappe.request = SimpleNamespace(method=method, path=path)
	assert bridge.serve_openai_challenge() is None
