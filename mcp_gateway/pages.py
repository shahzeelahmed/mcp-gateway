import secrets
from dataclasses import dataclass
from html import escape

from starlette.responses import HTMLResponse

from mcp_gateway.apps import App

# frappe-ui tokens (tailwind/tokens.js cssVariables), light then dark.
TOKENS = """
:root{--surface-base:oklch(1 0 0);--surface-gray-1:oklch(0.979 0 0);--surface-gray-2:oklch(0.964 0 0);--surface-gray-3:oklch(0.946 0 0);--surface-gray-9:oklch(0.341 0 0);--surface-gray-10:oklch(0.205 0 0);--outline-gray-2:oklch(0.913 0 0);--outline-gray-3:oklch(0.83 0 0);--outline-gray-4:oklch(0.683 0 0);--ink-base:oklch(1 0 0);--ink-gray-4:oklch(0.683 0 0);--ink-gray-5:oklch(0.586 0 0);--ink-gray-6:oklch(0.439 0 0);--ink-gray-7:oklch(0.341 0 0);--ink-gray-8:oklch(0.205 0 0);--ink-gray-9:oklch(0.168 0 0);--ink-red-4:oklch(0.556 0.198 26.552);color-scheme:light}
@media (prefers-color-scheme:dark){:root{--surface-base:oklch(0.205 0 0);--surface-gray-1:oklch(0.239 0 0);--surface-gray-2:oklch(0.281 0 0);--surface-gray-3:oklch(0.341 0 0);--surface-gray-9:oklch(0.885 0 0);--surface-gray-10:oklch(0.979 0 0);--outline-gray-2:oklch(0.341 0 0);--outline-gray-3:oklch(0.379 0 0);--outline-gray-4:oklch(0.457 0 0);--ink-base:oklch(0.205 0 0);--ink-gray-4:oklch(0.58 0 0);--ink-gray-5:oklch(0.58 0 0);--ink-gray-6:oklch(0.683 0 0);--ink-gray-7:oklch(0.754 0 0);--ink-gray-8:oklch(0.885 0 0);--ink-gray-9:oklch(0.979 0 0);--ink-red-4:oklch(0.639 0.196 24.565);color-scheme:dark}}
"""
STYLE = """
*{box-sizing:border-box}
body{margin:0;background:var(--surface-base);color:var(--ink-gray-8);font:14px/1.5 Inter,InterVariable,system-ui,-apple-system,sans-serif;-webkit-font-smoothing:antialiased}
.split{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);min-height:100vh}
.left{position:relative;display:flex;align-items:center;justify-content:center;padding:96px 24px 48px}
.brand{position:absolute;top:28px;left:32px;display:flex;align-items:center;gap:8px;font-weight:600;color:var(--ink-gray-9)}
.brand svg{width:22px;height:22px;border-radius:6px}
.inner{width:100%;max-width:380px}
.pair{display:flex;align-items:center;gap:0;margin-bottom:28px}
.mark{width:44px;height:44px;border-radius:10px;border:1px solid var(--outline-gray-2);background:var(--surface-gray-1);display:grid;place-items:center;font-weight:600;font-size:18px;color:var(--ink-gray-7);overflow:hidden}
.mark svg{width:44px;height:44px}
.wire{position:relative;width:56px;height:2px;background-image:linear-gradient(90deg,var(--outline-gray-3) 50%,transparent 50%);background-size:8px 2px;animation:flow 1.2s linear infinite}
.wire i{position:absolute;left:50%;top:50%;width:22px;height:22px;margin:-11px 0 0 -11px;border-radius:50%;background:var(--surface-base);border:1px solid var(--outline-gray-2);display:grid;place-items:center}
.wire svg{width:12px;height:12px;stroke:var(--ink-gray-5)}
h1{font-size:24px;line-height:1.25;font-weight:600;letter-spacing:-0.015em;color:var(--ink-gray-9);margin:0 0 6px}
.lead{color:var(--ink-gray-6);margin:0 0 28px}
form{display:flex;flex-direction:column}
label{font-size:13px;font-weight:500;color:var(--ink-gray-8);margin-bottom:6px}
input{height:36px;padding:0 12px;border-radius:8px;border:1px solid var(--surface-gray-2);background:var(--surface-gray-2);color:var(--ink-gray-8);font:inherit;outline:none;transition:background-color .15s,border-color .15s}
input::placeholder{color:var(--ink-gray-4)}
input:hover{background:var(--surface-gray-3)}
input:focus{background:var(--surface-base);border-color:var(--outline-gray-4)}
.hint{font-size:12px;color:var(--ink-gray-5);margin:6px 0 0}
.error{font-size:12px;color:var(--ink-red-4);margin:6px 0 0}
.btn{height:36px;border-radius:8px;font:inherit;font-weight:500;cursor:pointer;display:flex;align-items:center;justify-content:center;gap:8px;transition:background-color .15s,border-color .15s,transform .1s}
.btn:active{transform:scale(.985)}
.btn:disabled{cursor:default}
.solid{border:0;background:var(--surface-gray-10);color:var(--ink-base)}
.continue{margin-top:16px}
.center{text-align:center;margin:10px 0 4px}
.solid:hover{background:var(--surface-gray-9)}
.outline{border:1px solid var(--outline-gray-2);background:var(--surface-base);color:var(--ink-gray-8)}
.outline:hover{border-color:var(--outline-gray-3)}
.ghost{margin-top:8px;border:0;background:transparent;color:var(--ink-gray-6)}
.ghost:hover{color:var(--ink-gray-9)}
.alt{margin-top:20px;padding-top:16px;border-top:1px solid var(--outline-gray-2)}
.alt summary{list-style:none;display:flex;align-items:center;gap:6px;cursor:pointer;font-size:13px;font-weight:500;color:var(--ink-gray-6);transition:color .15s}
.alt summary::-webkit-details-marker{display:none}
.alt summary:hover{color:var(--ink-gray-9)}
.chevron{width:14px;height:14px;stroke:currentColor;transition:transform .18s}
.alt[open] .chevron{transform:rotate(90deg)}
.alt > .hint{margin:4px 0 16px 20px}
.alt[open] form{animation:rise .18s ease-out both}
.alt form{display:flex;flex-direction:column}
.spin{display:none;width:14px;height:14px;border-radius:50%;border:2px solid currentColor;border-right-color:transparent;animation:spin .7s linear infinite}
.busy .spin{display:block}
.foot{margin:28px 0 0;font-size:12px;color:var(--ink-gray-5)}
.foot b{font-weight:500;color:var(--ink-gray-7)}
.foot a{color:var(--ink-gray-6)}
.right{border-left:1px solid var(--outline-gray-2);background:var(--surface-gray-1);display:flex;align-items:center;justify-content:center;padding:48px 24px}
h2{font-size:13px;font-weight:500;color:var(--ink-gray-5);margin:0 0 12px}
ul{list-style:none;margin:0 0 28px;padding:0;display:flex;flex-direction:column;gap:12px}
li{display:flex;gap:10px;color:var(--ink-gray-8)}
li svg{flex:none;width:16px;height:16px;margin-top:2px;stroke:var(--ink-gray-5)}
.note{font-size:12px;color:var(--ink-gray-5);margin:0;padding-top:20px;border-top:1px solid var(--outline-gray-2)}
.rise{animation:rise .18s ease-out both}
.still .rise{animation:none}
.rise:nth-child(2){animation-delay:.04s}.rise:nth-child(3){animation-delay:.08s}.rise:nth-child(4){animation-delay:.12s}.rise:nth-child(5){animation-delay:.16s}
@keyframes rise{from{opacity:0;transform:translateY(4px)}}
@keyframes flow{to{background-position:16px 0}}
@keyframes spin{to{transform:rotate(360deg)}}
@media (max-width:900px){.split{grid-template-columns:1fr}.right{border-left:0;border-top:1px solid var(--outline-gray-2)}.left{padding-top:88px}}
@media (prefers-reduced-motion:reduce){*{animation:none!important;transition:none!important}}
"""
SCRIPT = """
document.querySelectorAll('form').forEach(form=>form.addEventListener('submit',e=>{const b=e.submitter;if(b&&b.value!=='cancel'){b.classList.add('busy');b.querySelector('.label').textContent='Connecting';}setTimeout(()=>document.querySelectorAll('button').forEach(x=>x.disabled=true),0);}));
"""
CHECK = "<svg viewBox='0 0 16 16' fill='none' stroke-width='1.5' stroke-linecap='round' stroke-linejoin='round'><path d='M3.5 8.5l3 3 6-7'/></svg>"
CROSS = "<svg viewBox='0 0 16 16' fill='none' stroke-width='1.5' stroke-linecap='round'><path d='M4.5 4.5l7 7M11.5 4.5l-7 7'/></svg>"
CHEVRON = "<svg class='chevron' viewBox='0 0 16 16' fill='none' stroke-width='1.5' stroke-linecap='round' stroke-linejoin='round'><path d='M6 4l4 4-4 4'/></svg>"
LOCK = "<svg viewBox='0 0 16 16' fill='none' stroke-width='1.5' stroke-linecap='round'><rect x='3.5' y='7' width='9' height='6.5' rx='1.5'/><path d='M5.5 7V5a2.5 2.5 0 0 1 5 0v2'/></svg>"


@dataclass(frozen=True)
class Consent:
	"""What the consent page shows."""

	app: App
	client_name: str
	redirect_host: str
	token: str
	loopback: bool
	frappe_cloud: bool = False
	terms_url: str | None = None
	privacy_url: str | None = None
	error: str = ""
	site: str = ""


def page(title: str, body: str, status: int = 200) -> HTMLResponse:
	nonce = secrets.token_urlsafe(16)
	csp = f"default-src 'none'; style-src 'unsafe-inline'; script-src 'nonce-{nonce}'; frame-ancestors 'none'; base-uri 'none'"
	headers = {"Content-Security-Policy": csp, "X-Frame-Options": "DENY", "Referrer-Policy": "no-referrer"}
	html = (
		"<!doctype html><html lang='en'><head><meta charset='utf-8'>"
		"<meta name='viewport' content='width=device-width,initial-scale=1'>"
		f"<title>{escape(title)}</title><style>{TOKENS}{STYLE}</style></head>"
		f"<body>{body}<script nonce='{nonce}'>{SCRIPT}</script></body></html>"
	)
	return HTMLResponse(html, status_code=status, headers=headers | {"Cache-Control": "no-store"})


def brand(app: App | None) -> str:
	if not app:
		return ""
	return f"<header class='brand'>{app.logo_svg}<span>{escape(app.name)}</span></header>"


def error_page(message: str, status: int = 400, app: App | None = None) -> HTMLResponse:
	body = f"""<div class='split' style='grid-template-columns:1fr'><main class='left'>{brand(app)}<div class='inner'>
<h1 class='rise'>Can't connect</h1><p class='lead rise'>{escape(message)}</p>
<p class='foot rise'>Close this tab and connect again from your AI app.</p></div></main></div>"""
	return page("Can't connect", body, status)


def consent_page(consent: Consent) -> HTMLResponse:
	"""Asks the person to allow the AI app, then how to find their site."""
	app, client = consent.app, escape(consent.client_name)
	still = " still" if consent.error else ""
	body = f"""<div class='split{still}'><main class='left'>{brand(app)}<div class='inner'>
{pair(consent)}
<h1 class='rise'>Connect {client} to {escape(app.name)}</h1>
<p class='lead rise'>{client} will read and change records in your {escape(app.name)} as you.</p>
{form(consent)}
{footer(consent)}
</div></main>{abilities(consent)}</div>"""
	return page(f"Connect {consent.client_name}", body, 400 if consent.error else 200)


def pair(consent: Consent) -> str:
	initial = escape(consent.client_name[:1].upper() or "A")
	return f"""<div class='pair rise' aria-hidden='true'><span class='mark'>{initial}</span>
<span class='wire'><i>{LOCK}</i></span><span class='mark'>{consent.app.logo_svg}</span></div>"""


def form(consent: Consent) -> str:
	"""Frappe Cloud first. The site address sits behind a link, for people with only a site login."""
	token = f"<input type='hidden' name='consent' value='{escape(consent.token)}'>"
	cancel = (
		"<button class='btn ghost' name='action' value='cancel'><span class='label'>Cancel</span></button>"
	)
	if not consent.frappe_cloud:
		return f"<form method='post' action='/authorize' class='rise'>{token}{site_fields(consent, 'solid')}{cancel}</form>"
	opened = " open" if consent.error else ""
	return f"""<form method='post' action='/authorize' class='rise'>{token}
<button class='btn solid first' name='action' value='frappe_cloud'><span class='spin'></span><span class='label'>Continue with Frappe Cloud</span></button>
<p class='hint center'>Sign in, then pick your site or start a free trial.</p>
{cancel}</form>
<details class='alt rise'{opened}><summary>{CHEVRON}<span>Sign in with your site address</span></summary>
<p class='hint'>For team members who sign in to their site directly.</p>
<form method='post' action='/authorize'>{token}{site_fields(consent, "outline")}</form>
</details>"""


def site_fields(consent: Consent, button: str) -> str:
	"""Its own form, so Enter in the field always means Continue with this site."""
	error = f"<p class='error' role='alert'>{escape(consent.error)}</p>" if consent.error else ""
	hint = "" if error else f"<p class='hint'>The address you open {escape(consent.app.name)} at.</p>"
	invalid = "aria-invalid='true'" if error else ""
	return f"""<label for='site'>Your site</label>
<input id='site' name='site' value='{escape(consent.site)}' placeholder='yourcompany.frappe.cloud' autocomplete='url' autocapitalize='off' spellcheck='false' {invalid}>
{error}{hint}
<button class='btn {button} continue' name='action' value='allow'><span class='spin'></span><span class='label'>Continue</span></button>"""


def footer(consent: Consent) -> str:
	links = [
		f"<a href='{escape(url)}' target='_blank' rel='noopener'>{label}</a>"
		for label, url in (("Terms", consent.terms_url), ("Privacy", consent.privacy_url))
		if url
	]
	warning = " A program on this computer will receive access." if consent.loopback else ""
	return f"""<p class='foot rise'>Access goes to <b>{escape(consent.redirect_host)}</b>.{warning}
You can disconnect any time from {escape(consent.client_name)} or your site. {" · ".join(links)}</p>"""


def abilities(consent: Consent) -> str:
	client = escape(consent.client_name)
	can = "".join(f"<li>{CHECK}<span>{escape(item)}</span></li>" for item in consent.app.can)
	cannot = "".join(f"<li>{CROSS}<span>{escape(item)}</span></li>" for item in consent.app.cannot)
	return f"""<aside class='right'><div class='inner'>
<h2 class='rise'>{client} can</h2><ul class='rise'>{can}</ul>
<h2 class='rise'>{client} can't</h2><ul class='rise'>{cannot}</ul>
<p class='note rise'>Your site checks every request against your role. This connection stores nothing from your {escape(consent.app.name)}.</p>
</div></aside>"""
