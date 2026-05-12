# Required Fields Validator MCP Server

This is a production-ready MCP app server for ChatGPT Developer Mode.

It provides:

- `GET /`
- `GET /privacy`
- `GET /terms`
- `GET /support`
- `GET /health`
- `GET /.well-known/openai-apps-challenge`
- `POST /mcp`

The server exposes a single tool: `requiredFieldsValidator`

It supports neutral, multi-scenario validation for:

- Meeting forms
- User registration forms
- API payloads
- Generic form submissions

## Start

```powershell
python server.py
```

Default listening address:

```text
http://127.0.0.1:8000
```

## Health Check

```powershell
Invoke-RestMethod http://127.0.0.1:8000/health
```

## Challenge Route

```powershell
$env:OPENAI_APPS_CHALLENGE='your-challenge-token'
Invoke-RestMethod http://127.0.0.1:8000/.well-known/openai-apps-challenge
```

## MCP Initialize

```powershell
Invoke-RestMethod `
  -Uri http://127.0.0.1:8000/mcp `
  -Method Post `
  -ContentType 'application/json' `
  -Body '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{}}'
```

## List Tools

```powershell
Invoke-RestMethod `
  -Uri http://127.0.0.1:8000/mcp `
  -Method Post `
  -ContentType 'application/json' `
  -Body '{"jsonrpc":"2.0","id":2,"method":"tools/list","params":{}}'
```

## Call the Tool

```powershell
Invoke-RestMethod `
  -Uri http://127.0.0.1:8000/mcp `
  -Method Post `
  -ContentType 'application/json' `
  -Body '{"jsonrpc":"2.0","id":3,"method":"tools/call","params":{"name":"requiredFieldsValidator","arguments":{"form_data":{"name":"Ada"},"required_fields":["name","email"]}}}'
```

## Multi-Scenario Examples

Meeting form:

```powershell
Invoke-RestMethod `
  -Uri http://127.0.0.1:8000/mcp `
  -Method Post `
  -ContentType 'application/json' `
  -Body '{"jsonrpc":"2.0","id":4,"method":"tools/call","params":{"name":"requiredFieldsValidator","arguments":{"form_data":{"name":"Bob","email":"bob@example.com","meeting_date":"2026-05-15","meeting_time":"10:00 AM"},"required_fields":["name","email","meeting_date","meeting_time","location","participants"]}}}'
```

User registration form:

```powershell
Invoke-RestMethod `
  -Uri http://127.0.0.1:8000/mcp `
  -Method Post `
  -ContentType 'application/json' `
  -Body '{"jsonrpc":"2.0","id":5,"method":"tools/call","params":{"name":"requiredFieldsValidator","arguments":{"form_data":{"username":"john_doe","password":"secure123"},"required_fields":["username","email","password"]}}}'
```

API payload:

```powershell
Invoke-RestMethod `
  -Uri http://127.0.0.1:8000/mcp `
  -Method Post `
  -ContentType 'application/json' `
  -Body '{"jsonrpc":"2.0","id":6,"method":"tools/call","params":{"name":"requiredFieldsValidator","arguments":{"form_data":{"product_id":12345},"required_fields":["product_id","quantity","price"]}}}'
```

Generic form submission:

```powershell
Invoke-RestMethod `
  -Uri http://127.0.0.1:8000/mcp `
  -Method Post `
  -ContentType 'application/json' `
  -Body '{"jsonrpc":"2.0","id":7,"method":"tools/call","params":{"name":"requiredFieldsValidator","arguments":{"form_data":{"event_name":"Conference","address":"123 Main St"},"required_fields":["event_name","location","date","participants"]}}}'
```

## Local Testing

```powershell
python -m unittest -v
```

## Temporary Public Tunnel

After the local service is running, use either of the following:

```powershell
cloudflared tunnel --url http://127.0.0.1:8000
```

```powershell
ngrok http 8000
```

Append `/mcp` to the generated public URL and use it as the MCP endpoint in Developer Mode.

For the public app pages, use the root URL directly:

- `/`
- `/privacy`
- `/terms`
- `/support`
- `/health`
- `/.well-known/openai-apps-challenge`
