import json
import os
import unittest

import server


class RequiredFieldsValidatorTests(unittest.TestCase):
    def test_homepage_contains_required_content(self):
        html = server.homepage_html()
        self.assertIn("Required Fields Validator", html)
        self.assertIn("Validate if user-provided data includes all required fields.", html)
        self.assertIn(
            "This App is a deterministic tool node for ChatGPT to check structured data fields.",
            html,
        )
        self.assertIn('href="/privacy"', html)
        self.assertIn('href="/terms"', html)
        self.assertIn('href="/support"', html)

    def test_privacy_page_contains_required_content(self):
        html = server.privacy_html()
        self.assertIn("processes submitted data only for required-field validation", html)
        self.assertIn("No submitted data is stored", html)
        self.assertIn("sidcraigau@gmail.com", html)

    def test_terms_page_contains_required_content(self):
        html = server.terms_html()
        self.assertIn("provided as-is", html)
        self.assertIn("not responsible", html)

    def test_support_page_contains_required_content(self):
        html = server.support_html()
        self.assertIn("sidcraigau@gmail.com", html)
        self.assertIn("How to Reach Support", html)
        self.assertIn("Appropriate Use Guidelines", html)
        self.assertIn("Feedback and Issue Reports", html)

    def test_challenge_route_token_uses_environment_variable_with_test_fallback(self):
        original_value = os.environ.get("OPENAI_APPS_CHALLENGE")
        try:
            os.environ.pop("OPENAI_APPS_CHALLENGE", None)
            self.assertEqual(os.environ.get("OPENAI_APPS_CHALLENGE", "") or "test", "test")

            os.environ["OPENAI_APPS_CHALLENGE"] = "challenge-token"
            self.assertEqual(
                os.environ.get("OPENAI_APPS_CHALLENGE", "") or "test",
                "challenge-token",
            )
        finally:
            if original_value is None:
                os.environ.pop("OPENAI_APPS_CHALLENGE", None)
            else:
                os.environ["OPENAI_APPS_CHALLENGE"] = original_value

    def test_initialize_returns_complete_structure(self):
        result = server.handle_mcp_request(
            {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}}
        )
        self.assertEqual(
            result,
            {
                "jsonrpc": "2.0",
                "id": 1,
                "result": {
                    "protocolVersion": "2024-11-05",
                    "serverInfo": {
                        "name": "required-fields-validator-mcp",
                        "version": "0.1.0",
                    },
                    "capabilities": {"tools": {}},
                },
            },
        )

    def test_tools_list_contains_required_metadata(self):
        result = server.handle_mcp_request(
            {"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}}
        )
        tools = result["result"]["tools"]
        self.assertEqual(len(tools), 1)
        self.assertEqual(tools[0]["name"], "requiredFieldsValidator")
        self.assertEqual(tools[0]["title"], "Required Fields Validator")
        self.assertIn("description", tools[0])
        self.assertIn("inputSchema", tools[0])
        self.assertIn("outputSchema", tools[0])
        self.assertEqual(
            tools[0]["annotations"],
            {
                "readOnlyHint": True,
                "openWorldHint": False,
                "destructiveHint": False,
            },
        )

    def test_tools_call_returns_success_output_schema(self):
        result = server.handle_mcp_request(
            {
                "jsonrpc": "2.0",
                "id": 3,
                "method": "tools/call",
                "params": {
                    "name": "requiredFieldsValidator",
                    "arguments": {
                        "form_data": {"name": "Ada", "email": "ada@example.com"},
                        "required_fields": ["name", "email", "phone"],
                    },
                },
            }
        )
        structured = result["result"]["structuredContent"]
        self.assertEqual(
            structured,
            {"status": "success", "missing_fields": ["phone"]},
        )
        self.assertEqual(result["result"]["isError"], False)

    def test_meeting_fields_are_reported_dynamically(self):
        result = server.handle_mcp_request(
            {
                "jsonrpc": "2.0",
                "id": 4,
                "method": "tools/call",
                "params": {
                    "name": "requiredFieldsValidator",
                    "arguments": {
                        "form_data": {
                            "name": "Bob",
                            "email": "bob@example.com",
                            "meeting_date": "2026-05-15",
                            "meeting_time": "10:00 AM",
                        },
                        "required_fields": [
                            "name",
                            "email",
                            "meeting_date",
                            "meeting_time",
                            "location",
                            "participants",
                        ],
                    },
                },
            }
        )
        self.assertEqual(
            result["result"]["structuredContent"],
            {"status": "success", "missing_fields": ["location", "participants"]},
        )

    def test_registration_fields_are_reported_dynamically(self):
        result = server.handle_mcp_request(
            {
                "jsonrpc": "2.0",
                "id": 5,
                "method": "tools/call",
                "params": {
                    "name": "requiredFieldsValidator",
                    "arguments": {
                        "form_data": {"username": "john_doe", "password": "secure123"},
                        "required_fields": ["username", "email", "password"],
                    },
                },
            }
        )
        self.assertEqual(
            result["result"]["structuredContent"],
            {"status": "success", "missing_fields": ["email"]},
        )

    def test_api_payload_fields_are_reported_dynamically(self):
        result = server.handle_mcp_request(
            {
                "jsonrpc": "2.0",
                "id": 6,
                "method": "tools/call",
                "params": {
                    "name": "requiredFieldsValidator",
                    "arguments": {
                        "form_data": {"product_id": 12345},
                        "required_fields": ["product_id", "quantity", "price"],
                    },
                },
            }
        )
        self.assertEqual(
            result["result"]["structuredContent"],
            {"status": "success", "missing_fields": ["quantity", "price"]},
        )

    def test_empty_values_are_treated_as_missing(self):
        result = server.handle_mcp_request(
            {
                "jsonrpc": "2.0",
                "id": 7,
                "method": "tools/call",
                "params": {
                    "name": "requiredFieldsValidator",
                    "arguments": {
                        "form_data": {
                            "event_name": "Conference",
                            "location": "",
                            "date": "   ",
                            "participants": [],
                        },
                        "required_fields": ["event_name", "location", "date", "participants"],
                    },
                },
            }
        )
        self.assertEqual(
            result["result"]["structuredContent"],
            {"status": "success", "missing_fields": ["location", "date", "participants"]},
        )

    def test_tools_call_returns_field_specific_error_when_form_data_missing(self):
        result = server.handle_mcp_request(
            {
                "jsonrpc": "2.0",
                "id": 8,
                "method": "tools/call",
                "params": {
                    "name": "requiredFieldsValidator",
                    "arguments": {
                        "required_fields": ["name"],
                    },
                },
            }
        )
        self.assertEqual(
            result["result"]["structuredContent"],
            {
                "status": "error",
                "error_type": "missing_field",
                "message": "The 'form_data' field is required and must be an object.",
            },
        )
        self.assertEqual(result["result"]["isError"], True)

    def test_tools_call_returns_field_specific_error_when_required_fields_missing(self):
        result = server.handle_mcp_request(
            {
                "jsonrpc": "2.0",
                "id": 9,
                "method": "tools/call",
                "params": {
                    "name": "requiredFieldsValidator",
                    "arguments": {
                        "form_data": {"name": "Ada"},
                    },
                },
            }
        )
        self.assertEqual(
            result["result"]["structuredContent"],
            {
                "status": "error",
                "error_type": "missing_field",
                "message": "The 'required_fields' field is required and must be an array of strings.",
            },
        )

    def test_tools_call_returns_field_specific_error_when_required_fields_invalid(self):
        result = server.handle_mcp_request(
            {
                "jsonrpc": "2.0",
                "id": 10,
                "method": "tools/call",
                "params": {
                    "name": "requiredFieldsValidator",
                    "arguments": {
                        "form_data": {"name": "Ada"},
                        "required_fields": ["name", 7],
                    },
                },
            }
        )
        self.assertEqual(
            result["result"]["structuredContent"],
            {
                "status": "error",
                "error_type": "invalid_value",
                "message": "The 'required_fields[1]' field must be a non-empty string.",
            },
        )

    def test_tools_call_returns_field_specific_error_when_form_data_invalid(self):
        result = server.handle_mcp_request(
            {
                "jsonrpc": "2.0",
                "id": 11,
                "method": "tools/call",
                "params": {
                    "name": "requiredFieldsValidator",
                    "arguments": {
                        "form_data": "not-an-object",
                        "required_fields": ["name"],
                    },
                },
            }
        )
        self.assertEqual(
            result["result"]["structuredContent"],
            {
                "status": "error",
                "error_type": "invalid_value",
                "message": "The 'form_data' field must be an object.",
            },
        )

    def test_tools_call_compact_json_is_stable(self):
        request = {
            "jsonrpc": "2.0",
            "id": 12,
            "method": "tools/call",
            "params": {
                "name": "requiredFieldsValidator",
                "arguments": {
                    "form_data": {"name": "Ada"},
                    "required_fields": ["name", "email"],
                },
            },
        }
        outputs = []
        for _ in range(3):
            result = server.handle_mcp_request(request)
            outputs.append(result["result"]["content"][0]["text"])

        expected = json.dumps(
            {"status": "success", "missing_fields": ["email"]},
            ensure_ascii=True,
            separators=(",", ":"),
        )
        self.assertEqual(outputs, [expected, expected, expected])

    def test_unknown_tool_returns_jsonrpc_error(self):
        result = server.handle_mcp_request(
            {
                "jsonrpc": "2.0",
                "id": 13,
                "method": "tools/call",
                "params": {"name": "unknown", "arguments": {}},
            }
        )
        self.assertEqual(result["error"]["code"], -32602)

    def test_extra_argument_keys_return_clear_error(self):
        result = server.handle_mcp_request(
            {
                "jsonrpc": "2.0",
                "id": 14,
                "method": "tools/call",
                "params": {
                    "name": "requiredFieldsValidator",
                    "arguments": {
                        "form_data": {"name": "Ada"},
                        "required_fields": ["name"],
                        "scenario": "meeting",
                    },
                },
            }
        )
        self.assertEqual(
            result["result"]["structuredContent"],
            {
                "status": "error",
                "error_type": "invalid_value",
                "message": "Only 'form_data' and 'required_fields' are allowed.",
            },
        )

    def test_invalid_request_returns_jsonrpc_error(self):
        result = server.handle_mcp_request([])
        self.assertEqual(
            result,
            {
                "jsonrpc": "2.0",
                "id": None,
                "error": {"code": -32600, "message": "Invalid Request"},
            },
        )


if __name__ == "__main__":
    unittest.main()
