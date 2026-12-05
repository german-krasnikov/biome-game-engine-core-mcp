"""Convert engine wire replies at the MCP tool boundary."""

from __future__ import annotations

import json

from fastmcp.exceptions import ToolError
from fastmcp.tools import ToolResult
from mcp_types import TextContent


def _json_object(value: object) -> dict | None:
    if isinstance(value, str) and value.lstrip().startswith("{"):
        try:
            value = json.loads(value)
        except ValueError:
            return None
    return value if isinstance(value, dict) else None


def mcp_tool_result(response: object, *, structured: bool = False) -> str | ToolResult:
    """Preserve text, raise on wire failures, and opt native objects into MCP structure."""
    candidate = _json_object(response)
    payload = response
    if candidate is not None and type(candidate.get("ok")) is bool and (
        "data" in candidate or "err" in candidate or candidate.keys() <= {"ok", "id", "op_id"}
    ):
        if not candidate["ok"]:
            raise ToolError(str(candidate.get("err") or "unknown"))
        payload = candidate.get("data", "")

    if structured and (data := _json_object(payload)) is not None:
        text = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
        return ToolResult(content=[TextContent(type="text", text=text)], structured_content=data)
    return payload if isinstance(payload, str) else str(payload)
