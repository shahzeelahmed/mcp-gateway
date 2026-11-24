import base64

import pytest

from mcp_gateway.config import load_settings


def key(byte: bytes) -> str:
	return base64.urlsafe_b64encode(byte * 32).decode().rstrip("=")


def test_plain_http_only_for_local_dev_sites():
	keys = f"k1:{key(b'a')}"
	assert load_settings({"GATEWAY_ISSUER": "http://mcpgw.localhost:8002", "GATEWAY_KEYS": keys}).issuer
	with pytest.raises(ValueError):
		load_settings({"GATEWAY_ISSUER": "http://localhost.example.com", "GATEWAY_KEYS": keys})


def test_newest_key_comes_first():
	settings = load_settings(
		{"GATEWAY_ISSUER": "https://gateway.example.com/", "GATEWAY_KEYS": f"k2:{key(b'b')},k1:{key(b'a')}"}
	)
	assert settings.issuer == "https://gateway.example.com"
	assert settings.current_key == "k2"
	assert settings.keys["k1"] == b"a" * 32


@pytest.mark.parametrize(
	"env",
	[
		{"GATEWAY_ISSUER": "http://gateway.example.com", "GATEWAY_KEYS": f"k1:{key(b'a')}"},
		{"GATEWAY_ISSUER": "https://gateway.example.com", "GATEWAY_KEYS": ""},
		{"GATEWAY_ISSUER": "https://gateway.example.com", "GATEWAY_KEYS": "k1:c2hvcnQ"},
	],
)
def test_bad_settings_are_refused(env):
	with pytest.raises(ValueError):
		load_settings(env)
