from dataclasses import dataclass


@dataclass(frozen=True)
class App:
	"""A Frappe app served at `/<slug>/mcp`, with its own scope and tools."""

	slug: str
	name: str
	scope: str


APPS = {app.slug: app for app in (App(slug="crm", name="Frappe CRM", scope="crm"),)}
