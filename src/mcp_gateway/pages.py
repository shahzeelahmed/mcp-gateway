from html import escape

from starlette.responses import HTMLResponse

HEADERS = {
	"Content-Security-Policy": "default-src 'none'; style-src 'unsafe-inline'; frame-ancestors 'none'; base-uri 'none'",
	"X-Frame-Options": "DENY",
	"Referrer-Policy": "no-referrer",
	"Cache-Control": "no-store",
}
STYLE = """
body{font:15px/1.5 system-ui,sans-serif;color:#171717;background:#fafafa;margin:0}
main{max-width:420px;margin:12vh auto;padding:0 16px}
h1{font-size:20px;margin:0 0 8px}p{margin:0 0 16px;color:#525252}
label{display:block;font-weight:600;margin:16px 0 6px}
input{width:100%;box-sizing:border-box;padding:10px 12px;border:1px solid #d4d4d4;border-radius:8px;font:inherit}
.row{display:flex;gap:8px;margin-top:20px}
button{flex:1;padding:10px;border-radius:8px;border:1px solid #d4d4d4;background:#fff;font:inherit;cursor:pointer}
button.primary{background:#171717;color:#fff;border-color:#171717}
.error{color:#b91c1c}.warn{color:#92400e}
"""


def page(title: str, body: str, status: int = 200) -> HTMLResponse:
	html = f"<!doctype html><html lang='en'><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'><title>{escape(title)}</title><style>{STYLE}</style></head><body><main>{body}</main></body></html>"
	return HTMLResponse(html, status_code=status, headers=HEADERS)


def error_page(message: str, status: int = 400) -> HTMLResponse:
	return page("Can't connect", f"<h1>Can't connect</h1><p>{escape(message)}</p>", status)


def consent_page(
	app_name: str, client_name: str, redirect_host: str, consent: str, loopback: bool, error: str = ""
) -> HTMLResponse:
	"""Asks the person to allow the AI app, and for the address of their site."""
	warning = "<p class='warn'>A program on this computer will receive access.</p>" if loopback else ""
	message = f"<p class='error'>{escape(error)}</p>" if error else ""
	body = f"""
<h1>Allow {escape(client_name)} to use {escape(app_name)}?</h1>
<p>{escape(client_name)} will read and change records in your {escape(app_name)} as you. Access goes to <b>{escape(redirect_host)}</b>.</p>
{warning}
<form method="post" action="/authorize">
<input type="hidden" name="consent" value="{escape(consent)}">
<label for="site">Your site address</label>
<input id="site" name="site" placeholder="yourcompany.frappe.cloud" autocomplete="url" autofocus>
{message}
<div class="row"><button name="action" value="cancel">Cancel</button><button class="primary" name="action" value="allow">Allow</button></div>
</form>"""
	return page(f"Allow {client_name}", body, 400 if error else 200)
