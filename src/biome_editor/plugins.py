"""Register trusted, compiled tool domains and store project-scoped plugin preferences."""

import json
import logging
import sqlite3
from contextlib import closing
from pathlib import Path

from biome_mcp.mcp.agent_catalog import AGENT_TOOLS, schema_type
from biome_mcp.mcp.agent_surface import AgentMCP
from fastmcp.tools import Tool
from mcp_types import ToolAnnotations

from biome_editor.interfaces import IPlugin, IPluginConfig, IPluginHost, PluginMeta


class PluginConfig(IPluginConfig):
    def __init__(self, project: Path, namespace: str):
        self.database = project / "local" / "biome-mcp" / "plugins.sqlite3"
        self.namespace = namespace

    def _query(self, sql, *args):
        self.database.parent.mkdir(parents=True, exist_ok=True)
        with closing(sqlite3.connect(self.database)) as db, db:
            db.execute("CREATE TABLE IF NOT EXISTS config (ns TEXT, key TEXT, value TEXT, PRIMARY KEY(ns, key))")
            return db.execute(sql, (self.namespace, *args)).fetchone()

    def _get(self, key, default, kind):
        row = self._query("SELECT value FROM config WHERE ns=? AND key=?", key)
        value = json.loads(row[0]) if row else default
        return value if type(value) is kind else default

    def _set(self, key, value, kind):
        if type(value) is not kind:
            raise TypeError(f"Expected {kind.__name__}")
        self._query("INSERT OR REPLACE INTO config VALUES (?, ?, ?)", key, json.dumps(value, allow_nan=False))

    def get_string(self, key, default=""):
        return self._get(key, default, str)

    def set_string(self, key, value):
        self._set(key, value, str)

    def get_bool(self, key, default=False):
        return self._get(key, default, bool)

    def set_bool(self, key, value):
        self._set(key, value, bool)

    def get_int(self, key, default=0):
        return self._get(key, default, int)

    def set_int(self, key, value):
        self._set(key, value, int)

    def get_float(self, key, default=0.0):
        return self._get(key, default, float)

    def set_float(self, key, value):
        self._set(key, value, float)

    def delete(self, key):
        self._query("DELETE FROM config WHERE ns=? AND key=?", key)


class CatalogPlugin(IPlugin):
    def __init__(self, name, registrar, bridge, host, *, catalog, engine):
        self._meta = PluginMeta(name=name, command_prefix="", description=f"{engine} {name} tools")
        self.catalog = catalog
        self.registrar = registrar
        self.bridge = bridge
        self.host = host
        self.config = PluginConfig(bridge.project_path, name) if bridge and bridge.project_path else None

    @property
    def meta(self):
        return self._meta

    def register_commands(self):
        self.registrar(self.host, self.bridge)

    def on_domain_reload(self):
        # The schema is frozen at server creation. Each tool resolves its active editor on use.
        pass

    def get_tool_subcategory(self, command):
        if command in self.host.get_owned_commands(self.meta.name):
            return self.catalog.get(command, {}).get("category")
        return None


class PluginHost(IPluginHost):
    def __init__(self):
        self.plugins = {}
        self.commands = {}
        self.owners = {}
        self.failures = []
        self._staging = None

    def register(self, plugin: IPlugin):
        name = plugin.meta.name
        if name in self.plugins:
            logging.getLogger(__name__).error("Duplicate plugin: %s", name)
            return
        self.plugins[name] = plugin

    def tool(self, **options):
        def collect(fn):
            if self._staging is None:
                raise RuntimeError("Register commands during a plugin registration callback")
            name = options.get("name", fn.__name__)
            if name in self._staging:
                raise ValueError(f"Duplicate command {name}")
            self._staging[name] = (fn, options)
            return fn
        return collect

    def register_all(self):
        commands, owners, failures = {}, {}, []
        for name, plugin in self.plugins.items():
            self._staging = {}
            try:
                plugin.register_commands()
                conflict = commands.keys() & self._staging.keys()
                if conflict:
                    raise ValueError(f"Conflicting tools: {sorted(conflict)}")
                commands.update(self._staging)
                owners.update(dict.fromkeys(self._staging, name))
            except Exception as exc:  # noqa: BLE001 -- isolate errors from each plugin callback.
                failures.append((name, str(exc)))
            finally:
                self._staging = None
        self.commands, self.owners, self.failures = commands, owners, failures

    def on_domain_reload(self):
        for name, plugin in self.plugins.items():
            try:
                plugin.on_domain_reload()
            except Exception as exc:  # noqa: BLE001 -- other plugins still receive the lifecycle event.
                self.failures.append((name, str(exc)))

    def get_owned_commands(self, plugin_name):
        return [name for name, owner in self.owners.items() if owner == plugin_name]

    def get_failed_plugins(self):
        return list(self.failures)

    def get_all(self):
        return list(self.plugins.values())


def _extension_descriptor(fn, options, category):
    # FastMCP excludes injected context and handles annotated/union argument types.
    tool = Tool.from_function(fn, description=options.get("description"), output_schema=None)
    schema = tool.parameters
    args = {
        name: {**part, "type": schema_type(part, schema)}
        for name, part in schema.get("properties", {}).items()
    }
    hints = options.get("annotations")
    if isinstance(hints, dict):
        hints = ToolAnnotations(**hints)
    return {
        "summary": tool.description or "",
        "category": category,
        "effect": "RO" if hints and hints.read_only_hint is True else "RW",
        "args": args,
    }


def register_domains(server, bridge, host=None, *, catalog, registrars, engine, plugin_factory=None):
    """Register trusted generated domains and publish the host's validated commands."""
    host = host if host is not None else PluginHost()
    for name, registrar in registrars.items():
        plugin = (
            CatalogPlugin(name, registrar, bridge, host, catalog=catalog, engine=engine)
            if plugin_factory is None
            else plugin_factory(name, registrar, bridge, host)
        )
        host.register(plugin)
    host.register_all()
    missing = catalog.keys() - host.commands.keys()
    if host.failures or missing:
        detail = f"{host.failures}"
        if missing:
            detail += f"; missing tools: {', '.join(sorted(missing))}"
        raise RuntimeError(f"Incomplete {engine} tool registration: {detail}")
    if isinstance(server, AgentMCP):
        extras = host.commands.keys() - catalog.keys()
        reserved = extras & AGENT_TOOLS
        if reserved:
            raise ValueError(f"Plugin names reserved for MCP discovery: {', '.join(sorted(reserved))}")
        extensions = {}
        for name in sorted(extras):
            fn, options = host.commands[name]
            owner = host.plugins[host.owners[name]]
            category = owner.get_tool_subcategory(name) or owner.meta.name
            extensions[name] = _extension_descriptor(fn, options, category)
        server.catalog.update(extensions)
    for fn, options in host.commands.values():
        server.tool(**options)(fn)
    return host
