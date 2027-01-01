"""MCPServer app: resources + get_bundle (Streamable HTTP)."""

from __future__ import annotations

import logging
from typing import Any

from mcp.server.mcpserver import MCPServer
from mcp.types import ToolAnnotations

from agent_config_mcp.bundle import build_bundle
from agent_config_mcp.catalog import (
    DocRef,
    projects_root,
    read_doc,
    shared_docs,
)

logger = logging.getLogger(__name__)

_INSTRUCTIONS = (
    "Agent Config MCP is read-only. It serves instruction markdown for lab agents.\n"
    "\n"
    "Map: rules/catalog.json — each entry is uri (MCP resource) → path under "
    "agent-foundry (usually rules/*.md). Handbook: skills_registry.md as "
    "agent-config://shared/skills-registry. Upstream sources for refresh: "
    "stash/rules-upstream.md.\n"
    "\n"
    "At session start call get_bundle(project=<folder>) once. Default mode=full "
    "returns every shared rule. Pass rule=<slug> for one document. "
    "Small/local models: get_bundle(mode='compact') for a short index. "
    "Optional agent=<id> adds config/agents/<id>.md. You can also read shared "
    "resources by uri (agent-config://shared/...). Does not replace graph-memory "
    "or Dead Simple Manager."
)


def create_mcp() -> MCPServer:
    mcp = MCPServer(
        name="agent-config",
        instructions=_INSTRUCTIONS,
    )
    root = projects_root()
    logger.info("agent-config catalog=rules/catalog.json projects=%s", root.name)

    def _register_resource(doc: DocRef) -> None:
        display = doc.rel_path or doc.path.name

        @mcp.resource(
            doc.uri,
            name=doc.uri.rsplit("/", 1)[-1],
            title=doc.title,
            description=f"Markdown: {display}",
            mime_type="text/markdown",
        )
        def _read() -> str:
            text, err = read_doc(doc)
            if err:
                raise FileNotFoundError(err)
            if text is None:
                raise FileNotFoundError(f"optional missing: {display}")
            return text

    for ref in shared_docs():
        _register_resource(ref)

    @mcp.tool(
        title="Get instruction bundle",
        description=(
            "Return shared lab instructions (from rules/ via rules/catalog.json, "
            "plus the skills_registry handbook). Default: all rules, mode=full. "
            "rule: optional slug/uri/filename for one document "
            "(e.g. lab-services, skills-registry). "
            "mode: full (default, complete texts) or compact (names + one-liners "
            "for small/local models). "
            "project: folder name (e.g. infra, graph-memory-mcp). "
            "agent: optional id for config/agents/<id>.md. "
            "Call once at session start."
        ),
        annotations=ToolAnnotations(readOnlyHint=True),
    )
    def get_bundle(
        project: str | None = None,
        agent: str | None = None,
        rule: str | None = None,
        mode: str | None = None,
    ) -> dict[str, Any]:
        try:
            return build_bundle(project=project, agent=agent, rule=rule, mode=mode)
        except ValueError as exc:
            return {
                "success": False,
                "catalog": "rules/catalog.json",
                "project": project,
                "agent": agent,
                "rule": rule,
                "mode": mode,
                "sections": [],
                "missing": [str(exc)],
                "bundle": "",
                "error": str(exc),
            }

    return mcp


def _mesh_transport_security():
    """Allow Tailscale / LAN Host headers (Serve proxies keep client Host)."""
    from mcp.server.transport_security import TransportSecuritySettings

    hosts = ["127.0.0.1:*", "localhost:*", "[::1]:*"]
    origins = [
        "http://127.0.0.1:*",
        "http://localhost:*",
        "http://[::1]:*",
    ]

    def _add(host: str) -> None:
        host = (host or "").strip().rstrip(".")
        if not host or host in ("127.0.0.1", "localhost", "::1"):
            return
        marker = f"{host}:*"
        if marker not in hosts:
            hosts.append(marker)
            origins.append(f"http://{host}:*")

    try:
        import json
        import subprocess

        ip4 = subprocess.check_output(
            ["tailscale", "ip", "-4"], text=True, timeout=2
        ).strip()
        if ip4:
            _add(ip4)
        raw = subprocess.check_output(
            ["tailscale", "status", "--json"], text=True, timeout=2
        )
        name = (json.loads(raw).get("Self") or {}).get("DNSName") or ""
        if name:
            _add(name)
    except (OSError, subprocess.SubprocessError, ValueError, KeyError):
        pass

    try:
        import socket

        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
            sock.connect(("1.1.1.1", 80))
            lan = sock.getsockname()[0]
        if lan and not lan.startswith("127."):
            _add(lan)
    except OSError:
        pass

    logger.info("MCP Host allowlist: %s", hosts)
    return TransportSecuritySettings(
        enable_dns_rebinding_protection=True,
        allowed_hosts=hosts,
        allowed_origins=origins,
    )


def create_app():
    """ASGI app for uvicorn (Streamable HTTP at /mcp)."""
    return create_mcp().streamable_http_app(
        streamable_http_path="/mcp",
        json_response=True,
        stateless_http=True,
        transport_security=_mesh_transport_security(),
        host="127.0.0.1",
    )
