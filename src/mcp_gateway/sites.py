import asyncio
import ipaddress
import re
import socket
from collections.abc import Awaitable, Callable
from urllib.parse import urlsplit

AUTHORIZE_PATH = "/api/method/frappe.integrations.oauth2.authorize"
TOKEN_PATH = "/api/method/frappe.integrations.oauth2.get_token"
REVOKE_PATH = "/api/method/frappe.integrations.oauth2.revoke_token"
MCP_PATH = "/api/v2/mcp"
HOST_PATTERN = re.compile(r"[a-z0-9]([a-z0-9-]*[a-z0-9])?(\.[a-z0-9]([a-z0-9-]*[a-z0-9])?)+")

Resolver = Callable[[str], Awaitable[list[str]]]


class InvalidSite(Exception):
	pass


def normalize_site(value: str, domains: tuple[str, ...]) -> str:
	"""A bare host under one of the allowed domains, from what a person typed."""
	value = value.strip().lower().removeprefix("https://").rstrip("/")
	parts = urlsplit(f"https://{value}")
	host = parts.hostname or ""
	if parts.username or parts.password or parts.port or parts.path or parts.query or parts.fragment:
		raise InvalidSite
	if not HOST_PATTERN.fullmatch(host) or not host.endswith(tuple(f".{domain}" for domain in domains)):
		raise InvalidSite
	return host


async def resolve_host(host: str) -> list[str]:
	try:
		infos = await asyncio.get_running_loop().getaddrinfo(host, 443, type=socket.SOCK_STREAM)
	except socket.gaierror as error:
		raise InvalidSite from error
	return [info[4][0] for info in infos]


async def ensure_public(host: str, resolver: Resolver = resolve_host) -> None:
	"""Refuse hosts that resolve to private, loopback, link-local or metadata addresses."""
	addresses = await resolver(host)
	if not addresses or not all(ipaddress.ip_address(address).is_global for address in addresses):
		raise InvalidSite


def site_url(host: str, path: str) -> str:
	return f"https://{host}{path}"
