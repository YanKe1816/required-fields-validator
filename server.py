import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from html import escape


PROTOCOL_VERSION = "2024-11-05"
SERVER_INFO = {"name": "required-fields-validator-mcp", "version": "0.1.0"}
TOOL_NAME = "requiredFieldsValidator"
TOOL_TITLE = "Required Fields Validator"
TOOL_DESCRIPTION = (
    "Use this tool when the user submits a meeting form, registration form, API "
    "payload, or generic form and needs to verify all required fields are present. "
    "The tool returns a list of missing fields. Do not use this tool for advice, "
    "suggestions, or any action beyond validation."
)
TOOL_INPUT_SCHEMA = {
    "type": "object",
    "properties": {
        "form_data": {
            "type": "object",
            "description": "Key-value pairs representing submitted form data.",
        },
        "required_fields": {
            "type": "array",
            "items": {"type": "string"},
            "description": "List of field names that must be present in the form.",
        },
    },
    "required": ["form_data", "required_fields"],
    "additionalProperties": False,
}
TOOL_OUTPUT_SCHEMA = {
    "type": "object",
    "properties": {
        "status": {"type": "string", "enum": ["success", "error"]},
        "missing_fields": {
            "type": "array",
            "items": {"type": "string"},
        },
    },
    "required": ["status", "missing_fields"],
    "additionalProperties": False,
}
TOOL_ANNOTATIONS = {
    "readOnlyHint": True,
    "openWorldHint": False,
    "destructiveHint": False,
}
SUPPORT_EMAIL = "sidcraigau@gmail.com"


def error_response(error_type, message):
    return {
        "status": "error",
        "error_type": error_type,
        "message": message,
    }


def missing_field_error(field_name, expected_type):
    return error_response(
        "missing_field",
        f"The '{field_name}' field is required and must be {expected_type}.",
    )


def invalid_field_error(field_name, expected_type):
    return error_response(
        "invalid_value",
        f"The '{field_name}' field must be {expected_type}.",
    )


def is_missing_value(form_data, field_name):
    if field_name not in form_data:
        return True

    value = form_data[field_name]
    if value is None:
        return True
    if isinstance(value, str) and not value.strip():
        return True
    if isinstance(value, (list, dict)) and not value:
        return True
    return False


def validate_required_fields(arguments):
    if not isinstance(arguments, dict):
        return error_response(
            "invalid_value",
            "The 'arguments' field must be an object with 'form_data' and 'required_fields'.",
        )

    if "form_data" not in arguments:
        return missing_field_error("form_data", "an object")
    if "required_fields" not in arguments:
        return missing_field_error("required_fields", "an array of strings")
    if set(arguments.keys()) != {"form_data", "required_fields"}:
        return error_response(
            "invalid_value",
            "Only 'form_data' and 'required_fields' are allowed.",
        )

    form_data = arguments["form_data"]
    required_fields = arguments["required_fields"]

    if not isinstance(form_data, dict):
        return invalid_field_error("form_data", "an object")
    if not isinstance(required_fields, list):
        return invalid_field_error("required_fields", "an array of strings")
    for index, field in enumerate(required_fields):
        if not isinstance(field, str) or not field.strip():
            return error_response(
                "invalid_value",
                f"The 'required_fields[{index}]' field must be a non-empty string.",
            )

    missing_fields = [field for field in required_fields if is_missing_value(form_data, field)]
    return {
        "status": "success",
        "missing_fields": missing_fields,
    }


def tool_definition():
    return {
        "name": TOOL_NAME,
        "title": TOOL_TITLE,
        "description": TOOL_DESCRIPTION,
        "inputSchema": TOOL_INPUT_SCHEMA,
        "outputSchema": TOOL_OUTPUT_SCHEMA,
        "annotations": TOOL_ANNOTATIONS,
    }


def initialize_result():
    return {
        "protocolVersion": PROTOCOL_VERSION,
        "serverInfo": SERVER_INFO,
        "capabilities": {
            "tools": {},
        },
    }


def jsonrpc_result(request_id, result):
    return {"jsonrpc": "2.0", "id": request_id, "result": result}


def jsonrpc_error(request_id, code, message):
    return {"jsonrpc": "2.0", "id": request_id, "error": {"code": code, "message": message}}


def tool_call_result(structured):
    compact_json = json.dumps(structured, ensure_ascii=True, separators=(",", ":"))
    return {
        "content": [{"type": "text", "text": compact_json}],
        "structuredContent": structured,
        "isError": structured["status"] == "error",
    }


def html_page(title, body_html):
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{escape(title)}</title>
  <style>
    :root {{
      --bg: #f7f4ef;
      --panel: #fffdfa;
      --text: #1f2933;
      --muted: #52606d;
      --accent: #8b5e34;
      --border: #dccfbd;
    }}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0;
      font-family: Georgia, "Times New Roman", serif;
      color: var(--text);
      background:
        radial-gradient(circle at top left, #fff7ed 0%, transparent 28%),
        linear-gradient(180deg, #efe7da 0%, var(--bg) 100%);
    }}
    main {{
      max-width: 860px;
      margin: 0 auto;
      padding: 48px 20px 72px;
    }}
    .panel {{
      background: var(--panel);
      border: 1px solid var(--border);
      border-radius: 18px;
      padding: 32px;
      box-shadow: 0 12px 32px rgba(31, 41, 51, 0.08);
    }}
    h1, h2 {{ line-height: 1.15; margin-top: 0; }}
    p, li {{ line-height: 1.6; color: var(--muted); }}
    a {{ color: var(--accent); }}
    code {{
      background: #f3e9d8;
      border-radius: 4px;
      padding: 0.12rem 0.35rem;
    }}
    nav {{
      display: flex;
      gap: 16px;
      flex-wrap: wrap;
      margin-top: 24px;
      padding-top: 20px;
      border-top: 1px solid var(--border);
    }}
    .eyebrow {{
      letter-spacing: 0.08em;
      text-transform: uppercase;
      font-size: 0.8rem;
      color: var(--accent);
      margin-bottom: 12px;
    }}
  </style>
</head>
<body>
  <main>
    <section class="panel">
      {body_html}
      <nav>
        <a href="/">Home</a>
        <a href="/privacy">Privacy</a>
        <a href="/terms">Terms</a>
        <a href="/support">Support</a>
      </nav>
    </section>
  </main>
</body>
</html>"""


def homepage_html():
    return html_page(
        "Required Fields Validator",
        """
        <div class="eyebrow">Required Fields Validator</div>
        <h1>Required Fields Validator</h1>
        <p>Validate if user-provided data includes all required fields.</p>
        <p>This App is a deterministic tool node for ChatGPT to check structured data fields.</p>
        <h2>Routes</h2>
        <ul>
          <li><code>GET /health</code> returns the server health status.</li>
          <li><code>POST /mcp</code> handles MCP initialize, tools/list, and tools/call requests.</li>
        </ul>
        """,
    )


def privacy_html():
    return html_page(
        "Privacy",
        f"""
        <div class="eyebrow">Privacy</div>
        <h1>Privacy</h1>
        <p>This App processes submitted data only for required-field validation during the current request.</p>
        <p>No submitted data is stored by the App and no submitted data is shared with external services.</p>
        <p>Operational logs may exist at the hosting platform level, subject to that platform's standard behavior.</p>
        <p>Contact: <a href="mailto:{SUPPORT_EMAIL}">{SUPPORT_EMAIL}</a></p>
        """,
    )


def terms_html():
    return html_page(
        "Terms",
        """
        <div class="eyebrow">Terms</div>
        <h1>Terms</h1>
        <p>This service is limited to deterministic validation of whether required fields are present in structured input.</p>
        <p>You are responsible for providing accurate input, reviewing outputs, and deciding how to use the validation results.</p>
        <p>The service is provided as-is. The developer is not responsible for incorrect use of the service or decisions made based on its results.</p>
        """,
    )


def support_html():
    support_path = os.path.join(os.path.dirname(__file__), "support.html")
    with open(support_path, "r", encoding="utf-8") as support_file:
        return support_file.read()


def handle_mcp_request(payload):
    if not isinstance(payload, dict):
        return jsonrpc_error(None, -32600, "Invalid Request")

    request_id = payload.get("id")
    method = payload.get("method")
    params = payload.get("params") or {}

    if method == "initialize":
        return jsonrpc_result(request_id, initialize_result())

    if method == "tools/list":
        return jsonrpc_result(request_id, {"tools": [tool_definition()]})

    if method == "tools/call":
        if not isinstance(params, dict):
            return jsonrpc_error(request_id, -32602, "Invalid params")
        if params.get("name") != TOOL_NAME:
            return jsonrpc_error(request_id, -32602, f"Unknown tool: {params.get('name')}")

        structured = validate_required_fields(params.get("arguments"))
        return jsonrpc_result(request_id, tool_call_result(structured))

    return jsonrpc_error(request_id, -32601, "Method not found")


class MCPRequestHandler(BaseHTTPRequestHandler):
    server_version = "RequiredFieldsValidatorMCP/0.1.0"

    def _write_json(self, status_code, payload):
        body = json.dumps(payload, ensure_ascii=True).encode("utf-8")
        self.send_response(status_code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _write_html(self, status_code, html_text):
        body = html_text.encode("utf-8")
        self.send_response(status_code)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _write_text(self, status_code, text_value):
        body = text_value.encode("utf-8")
        self.send_response(status_code)
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == "/":
            self._write_html(200, homepage_html())
            return
        if self.path == "/privacy":
            self._write_html(200, privacy_html())
            return
        if self.path == "/terms":
            self._write_html(200, terms_html())
            return
        if self.path == "/support":
            self._write_html(200, support_html())
            return
        if self.path == "/health":
            self._write_json(200, {"status": "ok"})
            return
        if self.path == "/.well-known/openai-apps-challenge":
            challenge_token = os.environ.get("OPENAI_APPS_CHALLENGE", "") or "test"
            self._write_text(200, challenge_token)
            return
        if self.path == "/mcp":
            self._write_json(405, {"error": "MCP only accepts POST"})
            return

        self._write_json(404, {"error": "Not found"})

    def do_POST(self):
        if self.path != "/mcp":
            self._write_json(404, {"error": "Not found"})
            return

        try:
            content_length = int(self.headers.get("Content-Length", "0"))
            raw_body = self.rfile.read(content_length)
            payload = json.loads(raw_body.decode("utf-8"))
        except (ValueError, json.JSONDecodeError):
            self._write_json(400, jsonrpc_error(None, -32700, "Parse error"))
            return

        response = handle_mcp_request(payload)
        self._write_json(200, response)

    def log_message(self, format_string, *args):
        return


def run():
    port = int(os.environ.get("PORT", "8000"))
    server = ThreadingHTTPServer(("0.0.0.0", port), MCPRequestHandler)
    try:
        print(f"Required Fields Validator MCP server listening on http://127.0.0.1:{port}")
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    run()
