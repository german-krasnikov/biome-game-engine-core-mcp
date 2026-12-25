"""Render Python registrations for engine tools that forward to a named native method."""

import keyword
from pathlib import Path
from pprint import pformat

from product_codegen import read_tool_catalog


# DSL scalar -> compact catalog spelling and strict FastMCP parameter annotation.
_PARAMETERS = {
    "str": ("string", "StrictStr"),
    "int": ("int", "StrictInt"),
    "float": ("float", "StrictFloat"),
    "bool": ("bool", "StrictBool"),
    "Any": ("any", "JsonValue"),
}


def render_forward_tools(source: Path) -> str:
    """Compile the catalog and native invocation from the same validated TOOL records."""
    catalog = {}
    definitions = []
    imports = set()
    for tool in read_tool_catalog(source, object()):
        name, effect, handler = tool["name"], tool["effect"], tool["func"]
        if not tool["forward"] or tool["level"] != "ALWAYS" or not handler:
            raise ValueError(f"{name} must declare FORWARD, FUNC and LEVEL ALWAYS")
        if name in catalog or keyword.iskeyword(name) or keyword.iskeyword(handler):
            raise ValueError(f"Invalid or duplicate forwarded tool {name}")
        args = {}
        signature = []
        values = []
        for arg in tool["args"]:
            key = arg["name"]
            if key in args or keyword.iskeyword(key) or arg["internal_name"] is not None:
                raise ValueError(f"Invalid or remapped argument {name}.{key}")
            if arg["type"] not in _PARAMETERS:
                raise ValueError(f"Unsupported forwarded argument type {arg['type']} at {name}.{key}")
            kind, annotation = _PARAMETERS[arg["type"]]
            imports.add(annotation)
            args[key] = {"type": kind, "required": arg["required"]}
            default = ""
            if not arg["required"]:
                raw = arg["default"]
                if kind == "bool":
                    if raw not in ("true", "false"):
                        raise ValueError(f"Bool default must be 'true' or 'false' at {name}.{key}: {raw!r}")
                    coerced: object = raw == "true"
                else:
                    coerced = raw
                args[key]["default"] = coerced
                default = f" = {coerced!r}"
            field = f"Field(description={arg['description']!r}" + (", allow_inf_nan=False)" if kind == "float" else ")")
            signature.append(f"        {key}: Annotated[{annotation}, {field}]{default},")
            values.append(f"{key}={key}")
        catalog[name] = {field: tool[field] for field in ("category", "summary", "effect", "tags")}
        catalog[name]["args"] = args
        definitions.extend([
            "    @server.tool(",
            f"        description={tool['summary']!r},",
            "        annotations=ToolAnnotations(",
            f"            readOnlyHint={effect == 'RO'},",
            f"            destructiveHint={effect in {'RW', 'DEL'}},",
            f"            idempotentHint={effect == 'RW_IDEM'},",
            "            openWorldHint=False,",
            "        ),",
            "    )",
            f"    async def {name}(",
            *(["        *,"] if args else []),
            *signature,
            "    ) -> ToolResult:",
            f"        return await invoke({', '.join([f'bridge.{handler}', *values])})",
            "",
        ])
    if not catalog:
        raise ValueError(f"Empty forwarded tool surface at {source}")
    return "\n".join([
        f"# Generated from {source.name} by Biome DSL. Do not edit.",
        *(['from typing import Annotated', ''] if imports else []),
        "from fastmcp.tools import ToolResult",
        "from mcp_types import ToolAnnotations",
        *(["from pydantic import " + ", ".join(sorted({"Field", *imports}))] if imports else []),
        "",
        f"TOOL_SPECS = {pformat(catalog, sort_dicts=False)}",
        "",
        "",
        "def register_all(server, bridge, invoke) -> None:",
        *definitions,
    ])
