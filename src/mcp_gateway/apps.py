from dataclasses import dataclass


@dataclass(frozen=True)
class App:
	"""A Frappe app served at `/<slug>/mcp`, with its own scope and tools. `site_client_id` is the
	public OAuth client the app creates on every site, whose only redirect is this gateway."""

	slug: str
	name: str
	scope: str
	site_client_id: str = "mcp-gateway"


APPS = {app.slug: app for app in (App(slug="crm", name="Frappe CRM", scope="crm"),)}
