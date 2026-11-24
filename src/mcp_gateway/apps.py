from dataclasses import dataclass

from mcp_gateway.tools import CRM_INSTRUCTIONS, CRM_TOOLS, Tool


@dataclass(frozen=True)
class App:
	"""A Frappe app served at `/<slug>/mcp`, with its own scope and tools. `site_client_id` is the
	public OAuth client the app creates on every site, whose only redirect is this gateway."""

	slug: str
	name: str
	scope: str
	tools: tuple[Tool, ...] = ()
	instructions: str = ""
	site_client_id: str = "mcp-gateway"

	def tool(self, name: str) -> Tool | None:
		return next((tool for tool in self.tools if tool.name == name), None)


APPS = {
	app.slug: app
	for app in (
		App(slug="crm", name="Frappe CRM", scope="crm", tools=CRM_TOOLS, instructions=CRM_INSTRUCTIONS),
	)
}
