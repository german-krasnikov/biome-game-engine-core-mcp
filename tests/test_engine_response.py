import json

import pytest
from fastmcp import FastMCP
from fastmcp.exceptions import ToolError
from fastmcp.experimental.client.code_mode import CodeModeClient
from fastmcp.tools import ToolResult
from fastmcp.utilities.tests import asgi_server

from biome_editor.engine_response import mcp_tool_result


@pytest.mark.parametrize("encoded", [False, True])
def test_wire_response_conversion_preserves_text_and_supports_explicit_structure(encoded):
    text = "  text from the editor\n"
    raw = {"ok": True, "data": text, "err": None}
    assert mcp_tool_result(json.dumps(raw) if encoded else raw) == text
    assert mcp_tool_result(json.dumps(raw) if encoded else raw, structured=True) == text

    payload = {"nodes": [{"id": "树"}], "next_cursor": "next"}
    raw = {"ok": True, "data": json.dumps(payload) if encoded else payload}
    result = mcp_tool_result(json.dumps(raw) if encoded else raw, structured=True)
    assert isinstance(result, ToolResult)
    assert result.structured_content == payload
    assert json.loads(result.content[0].text) == payload


def test_text_and_json_looking_text_remain_unchanged_without_opt_in():
    for text in ("ok\n", '{ "nodes": [] }', '{"ok": false, "rows": []}', "{invalid object"):
        assert mcp_tool_result(text) == text
    assert mcp_tool_result({"ok": True, "data": {"rows": []}}) == "{'rows': []}"


@pytest.mark.parametrize("encoded", [False, True])
def test_failed_wire_response_raises_tool_error(encoded):
    raw = {"ok": False, "data": "", "err": "editor rejected depth"}
    with pytest.raises(ToolError, match="editor rejected depth"):
        mcp_tool_result(json.dumps(raw) if encoded else raw, structured=True)


@pytest.mark.asyncio
async def test_wire_error_is_mcp_error_and_aborts_dependent_composition():
    server = FastMCP("editor-reply")
    calls = []

    @server.tool(output_schema=None)
    def read(ok: bool = False) -> str | ToolResult:
        calls.append("read")
        if ok:
            return mcp_tool_result({"ok": True, "data": {"nodes": [], "next_cursor": "next"}}, structured=True)
        return mcp_tool_result('{"ok":false,"err":"invalid tree limit"}')

    @server.tool()
    def dependent() -> str:
        calls.append("dependent")
        return "unexpected"

    async with asgi_server(server) as app:
        async with app.client() as client:
            success = await client.call_tool("read", {"ok": True})
            assert success.structured_content == {"nodes": [], "next_cursor": "next"}
            result = await client.call_tool("read", {}, raise_on_error=False)
            assert result.is_error
            assert result.content[0].text == "invalid tree limit"

        async with CodeModeClient(app.client()) as client:
            result = await client.call_tool("execute", {
                "code": 'await call_tool("read", {})\nreturn await call_tool("dependent", {})',
            }, raise_on_error=False)
            assert result.is_error
            assert "invalid tree limit" in result.content[0].text

    assert calls == ["read", "read", "read"]
