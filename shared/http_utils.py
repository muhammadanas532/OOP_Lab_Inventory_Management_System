import json
import mimetypes
import os


class AppError(Exception):
    """Expected API or domain error mapped to a clean HTTP status code."""

    def __init__(self, message, status_code=400):
        super().__init__(message)
        self.message = str(message)
        self.status_code = status_code


def send_json(handler, payload, status_code=200):
    body = json.dumps(payload).encode("utf-8")
    handler.send_response(status_code)
    handler.send_header("Content-Type", "application/json; charset=utf-8")
    handler.send_header("Content-Length", str(len(body)))
    handler.send_header("Cache-Control", "no-store")
    handler.end_headers()
    handler.wfile.write(body)


def send_html(handler, html_text, status_code=200):
    body = html_text.encode("utf-8")
    handler.send_response(status_code)
    handler.send_header("Content-Type", "text/html; charset=utf-8")
    handler.send_header("Content-Length", str(len(body)))
    handler.send_header("Cache-Control", "no-store")
    handler.end_headers()
    handler.wfile.write(body)


def send_text(handler, text, content_type="text/plain; charset=utf-8", status_code=200, download_name=None):
    body = text.encode("utf-8")
    handler.send_response(status_code)
    handler.send_header("Content-Type", content_type)
    handler.send_header("Content-Length", str(len(body)))
    if download_name:
        handler.send_header("Content-Disposition", f'attachment; filename="{download_name}"')
    handler.send_header("Cache-Control", "no-store")
    handler.end_headers()
    handler.wfile.write(body)


def read_json_body(handler):
    length_header = handler.headers.get("Content-Length", "0")
    try:
        length = int(length_header)
    except ValueError as exc:
        raise AppError("Invalid Content-Length header.", 400) from exc
    if length <= 0:
        return {}
    raw = handler.rfile.read(length)
    try:
        data = json.loads(raw.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise AppError("Request body must be valid JSON.", 400) from exc
    if not isinstance(data, dict):
        raise AppError("JSON body must be an object.", 400)
    return data


def safe_send_file(handler, base_dir, relative_path):
    # Prevent path traversal and only serve files inside the requested frontend folder.
    base_real = os.path.realpath(base_dir)
    target_real = os.path.realpath(os.path.join(base_real, relative_path))
    if not target_real.startswith(base_real + os.sep) and target_real != base_real:
        send_json(handler, {"error": "Access denied."}, 403)
        return
    if not os.path.isfile(target_real):
        send_json(handler, {"error": "File not found."}, 404)
        return
    content_type, _ = mimetypes.guess_type(target_real)
    if content_type is None:
        content_type = "application/octet-stream"
    if content_type.startswith("text/") or content_type == "application/javascript":
        content_type += "; charset=utf-8"
    with open(target_real, "rb") as handle:
        data = handle.read()
    handler.send_response(200)
    handler.send_header("Content-Type", content_type)
    handler.send_header("Content-Length", str(len(data)))
    handler.send_header("Cache-Control", "no-store")
    handler.end_headers()
    handler.wfile.write(data)
