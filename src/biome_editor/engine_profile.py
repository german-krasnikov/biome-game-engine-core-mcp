"""Shared engine tool registration, profiles, and discovery guides."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from copy import deepcopy
from typing import Any

from biome_mcp.mcp.agent_surface import AgentMCP
from biome_mcp.mcp.compose import SchemaHook, strip_titles
from biome_mcp.mcp.skills import DEFAULT_BATCH_SKILL, BatchSkill, register_skills
from fastmcp import Context


def normalize_catalog(catalog: Mapping[str, dict]) -> dict[str, dict]:
    """Convert generated list or mapping arguments to the AgentMCP named mapping.

    Older generators put a null placeholder on required arguments. Optional null
    defaults are real values and remain present.
    """
    normalized = deepcopy(dict(catalog))
    for name, spec in normalized.items():
        args = spec.get("args", {})
        named = args.items() if isinstance(args, Mapping) else (
            (argument["name"], {key: value for key, value in argument.items() if key != "name"})
            for argument in args
        )
        parameters = {}
        for arg_name, argument in named:
            if arg_name in parameters:
                raise ValueError(f"{name} has duplicate argument {arg_name}")
            required = argument.setdefault("required", "default" not in argument)
            if type(required) is not bool:
                raise ValueError(f"{name}.{arg_name} required must be a boolean")
            if required:
                argument.pop("default", None)
            parameters[arg_name] = argument
        spec["args"] = parameters
    return normalized


def _close_argument_schema(_name: str, schema: dict) -> None:
    schema.setdefault("additionalProperties", False)


def create_engine_server(
    name: str,
    *,
    catalog: Mapping[str, dict],
    compact: bool = False,
    schema_hooks: Sequence[SchemaHook] | None = None,
    reject_unknown_args: bool = True,
    **kwargs: Any,
) -> AgentMCP:
    """Create an engine server. Register the adapter's own tools before its surface."""
    hooks = (strip_titles, _close_argument_schema) if schema_hooks is None else schema_hooks
    return AgentMCP(
        name, catalog=normalize_catalog(catalog), compact=compact,
        schema_hooks=hooks, reject_unknown_args=reject_unknown_args, **kwargs,
    )


def register_engine_surface(server: AgentMCP, *, batch: BatchSkill = DEFAULT_BATCH_SKILL) -> None:
    """Publish the engine profile, native skill, and authorized discovery guides."""
    server.register_agent_tools()

    async def namespace_help(ctx: Context) -> dict[str, str]:
        visible = await server.visible_engine_tools(ctx)
        groups: dict[str, list[str]] = {}
        for tool in sorted(visible, key=lambda tool: tool.name):
            spec = server.catalog[tool.name]
            rows = groups.setdefault(spec["category"], [])
            rows.append(f"{tool.name} [{spec['effect']}] {spec['summary']}")
        return {key: "\n".join(rows) for key, rows in groups.items()}

    register_skills(server, batch=batch, namespace_provider=namespace_help)
