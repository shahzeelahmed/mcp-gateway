import importlib.util
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import pytest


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
