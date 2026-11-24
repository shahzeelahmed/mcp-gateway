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
	logo_svg: str = ""
	can: tuple[str, ...] = ()
	cannot: tuple[str, ...] = ()
	central_product: str = ""
	site_client_id: str = "mcp-gateway"

	def tool(self, name: str) -> Tool | None:
		return next((tool for tool in self.tools if tool.name == name), None)


CRM_LOGO = (
	"<svg viewBox='0 0 300 300' xmlns='http://www.w3.org/2000/svg'><path d='M214.286 0H85.714C38.376 0 0 38.376 0 85.714v128.572"
	"C0 261.624 38.376 300 85.714 300h128.572C261.624 300 300 261.624 300 214.286V85.714C300 38.376 261.624 0 214.286 0Z'"
	" fill='#EF0BF5'/><path d='M64.214 90.301v21.561h150.125v28.352l-54.152 52.932v15.847l-20.482-.108v-15.739l-54.044-52.932"
	"H64.214v9.055l54.045 52.933v28.028l63.375.539v-28.567l54.152-52.933V90.301H64.214Z' fill='white'/></svg>"
)
CRM = App(
	slug="crm",
	name="Frappe CRM",
	scope="crm",
	tools=CRM_TOOLS,
	instructions=CRM_INSTRUCTIONS,
	logo_svg=CRM_LOGO,
	can=(
		"Find and read leads, deals, contacts, organizations, notes, tasks and call logs",
		"Create and update records",
		"Add comments and convert leads to deals",
	),
	cannot=(
		"Delete records",
		"See or change anything your role doesn't allow",
		"Reach other apps or settings on your site",
	),
	central_product="crm",
)
APPS = {app.slug: app for app in (CRM,)}
