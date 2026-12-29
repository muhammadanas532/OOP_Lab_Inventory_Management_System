import html
import os
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

from shared.http_utils import AppError, safe_send_file, send_html, send_json
from shared.registry import AppRegistry
from shared.storage import JsonStore


def build_app(root_dir=None, store_path=None):
    if root_dir is None:
        root_dir = os.path.dirname(os.path.abspath(__file__))
    store = JsonStore(store_path)
    registry = AppRegistry(root_dir, store)
    registry.discover_modules()
    registry.run_seed_hooks(force=False)
    return registry


def render_nav(registry, active_path):
    groups = {}
    group_order = []
    for page in registry.pages:
        g = page["group"]
        if g not in groups:
            groups[g] = []
            group_order.append(g)
        groups[g].append(page)

    chunks = []
    for g in group_order:
        chunks.append('<div class="nav-group">')
        chunks.append(f'<div class="nav-group-label">{html.escape(g)}</div>')
        for page in groups[g]:
            cls = "nav-link active" if page["path"] == active_path else "nav-link"
            chunks.append(
                f'<a class="{cls}" href="{html.escape(page["path"])}">{html.escape(page["title"])}</a>'
            )
        chunks.append("</div>")
    return "\n".join(chunks)


def render_shell(registry, title, content_html, active_path, js_url=None):
    shell_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "shared", "web", "shell.html")
    with open(shell_path, "r", encoding="utf-8") as handle:
        shell = handle.read()
    script_tag = f'<script src="{html.escape(js_url)}"></script>' if js_url else ""
    shell = shell.replace("{{PAGE_TITLE}}", html.escape(title))
    shell = shell.replace("{{NAV_HTML}}", render_nav(registry, active_path))
    shell = shell.replace("{{PAGE_CONTENT}}", content_html)
    shell = shell.replace("{{PAGE_SCRIPT}}", script_tag)
    return shell


def render_mro_page(registry):
    sections = []
    for mod in registry.get_mro_report():
        rows = []
        for cls_info in mod["classes"]:
            bases = ", ".join(cls_info["bases"])
            chain = " -> ".join(cls_info["mro"])
            rows.append(
                "<tr>"
                f"<td><strong>{html.escape(cls_info['class_name'])}</strong></td>"
                f"<td>{html.escape(bases)}</td>"
                f"<td><code>{html.escape(chain)}</code></td>"
                "</tr>"
            )
        sections.append(
            '<section class="panel">'
            f'<div class="panel-header"><h2 class="panel-title">{html.escape(mod["module"])}</h2></div>'
            '<div class="table-wrap"><table><thead><tr>'
            "<th>Class</th><th>Direct Bases</th><th>Method Resolution Order (MRO)</th>"
            f'</tr></thead><tbody>{"".join(rows)}</tbody></table></div></section>'
        )
    if not sections:
        sections.append('<div class="state-box">No modules loaded.</div>')
    return render_shell(registry, "Method Resolution Order (MRO)", "\n".join(sections), "/system/mro")


def create_handler_class(registry):
    shared_web_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "shared", "web")
    page_by_path = {page["path"]: page for page in registry.pages}
    page_by_id = {page["id"]: page for page in registry.pages}

    class AppRequestHandler(BaseHTTPRequestHandler):
        def log_message(self, fmt, *args):
            return

        def _handle(self, method):
            parsed = urlparse(self.path)
            path = parsed.path
            query = parse_qs(parsed.query)

            try:
                if path == "/api/system/modules" and method == "GET":
                    send_json(self, {"modules": registry.modules})
                    return

                if path == "/api/system/mro" and method == "GET":
                    send_json(self, {"modules": registry.get_mro_report()})
                    return

                if path == "/api/system/reset" and method == "POST":
                    registry.run_seed_hooks(force=True)
                    send_json(self, {"status": "ok", "message": "Demo data reset successfully."})
                    return

                if path.startswith("/api/"):
                    handler_fn, params = registry.match_route(method, path)
                    if handler_fn is None:
                        send_json(self, {"error": f"Endpoint not found: {method} {path}"}, 404)
                        return
                    handler_fn(self, params, query)
                    return

                if method != "GET":
                    send_json(self, {"error": "Method not allowed."}, 405)
                    return

                if path == "/":
                    target = registry.get_home_path()
                    self.send_response(302)
                    self.send_header("Location", target)
                    self.end_headers()
                    return

                if path.startswith("/shared/"):
                    rel = path[len("/shared/"):]
                    safe_send_file(self, shared_web_dir, rel)
                    return

                if path.startswith("/module-assets/") and path.endswith(".js"):
                    page_id = path[len("/module-assets/"):-3]
                    page = page_by_id.get(page_id)
                    if page is None or not page.get("js_file"):
                        send_json(self, {"error": "Script not found."}, 404)
                        return
                    js_dir = os.path.dirname(page["js_file"])
                    js_name = os.path.basename(page["js_file"])
                    safe_send_file(self, js_dir, js_name)
                    return

                if path == "/system/mro":
                    send_html(self, render_mro_page(registry))
                    return

                if path == "/no-modules":
                    html_body = '<div class="state-box">No Member_* modules were found in this workspace.</div>'
                    send_html(self, render_shell(registry, "No Modules Found", html_body, "/no-modules"))
                    return

                page = page_by_path.get(path)
                if page is not None:
                    with open(page["html_file"], "r", encoding="utf-8") as handle:
                        content_html = handle.read()
                    js_url = f"/module-assets/{page['id']}.js" if page.get("js_file") else None
                    send_html(self, render_shell(registry, page["title"], content_html, path, js_url=js_url))
                    return

                send_html(
                    self,
                    render_shell(
                        registry,
                        "Page Not Found",
                        '<div class="state-box state-error">The requested page does not exist.</div>',
                        path,
                    ),
                    status_code=404,
                )
            except AppError as exc:
                send_json(self, {"error": exc.message}, exc.status_code)
            except Exception:
                # Never expose tracebacks to the client.
                send_json(self, {"error": "An unexpected server error occurred."}, 500)

        def do_GET(self):
            self._handle("GET")

        def do_POST(self):
            self._handle("POST")

        def do_PUT(self):
            self._handle("PUT")

        def do_DELETE(self):
            self._handle("DELETE")

    return AppRequestHandler


def run_server(port=8080):
    registry = build_app()
    handler_cls = create_handler_class(registry)
    # Bind strictly to 127.0.0.1 for local offline safety.
    server = ThreadingHTTPServer(("127.0.0.1", port), handler_cls)
    print(f"Smart Inventory Management System running at http://127.0.0.1:{port}")
    print(f"Loaded modules: {[m['key'] for m in registry.modules]}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nServer stopped.")
    finally:
        server.server_close()


if __name__ == "__main__":
    cli_port = 8080
    if len(sys.argv) > 1 and sys.argv[1].isdigit():
        cli_port = int(sys.argv[1])
    elif os.environ.get("PORT", "").isdigit():
        cli_port = int(os.environ["PORT"])
    run_server(cli_port)
