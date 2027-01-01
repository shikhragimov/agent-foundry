from __future__ import annotations

import argparse
import logging
import socket
from typing import Iterable


def _lan_ipv4() -> str | None:
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
            sock.connect(("1.1.1.1", 80))
            ip = sock.getsockname()[0]
        if ip and not ip.startswith("127."):
            return ip
    except OSError:
        return None
    return None


def _open_socket(host: str, port: int) -> socket.socket:
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    sock.bind((host, port))
    sock.listen(2048)
    sock.set_inheritable(True)
    return sock


def _bind_hosts(hosts: Iterable[str], port: int) -> list[socket.socket]:
    log = logging.getLogger(__name__)
    socks: list[socket.socket] = []
    for host in hosts:
        try:
            socks.append(_open_socket(host, port))
            log.info("bound %s:%s", host, port)
        except OSError as exc:
            log.warning("skip bind %s:%s (%s)", host, port, exc)
    if not socks:
        raise SystemExit(f"could not bind any of {list(hosts)} on port {port}")
    return socks


def main() -> None:
    parser = argparse.ArgumentParser(
        prog="agent-config-mcp",
        description="Serve agent instruction markdown over Streamable HTTP MCP.",
    )
    parser.add_argument(
        "--host",
        default="0.0.0.0",
        help="Bind address (default 0.0.0.0 = all; falls back to localhost+LAN if busy).",
    )
    parser.add_argument("--port", type=int, default=8090)
    parser.add_argument(
        "--projects-root",
        default=None,
        help="Override AGENT_CONFIG_PROJECTS_ROOT (default: parent of agent-foundry).",
    )
    parser.add_argument(
        "--log-level",
        default="INFO",
        choices=["CRITICAL", "ERROR", "WARNING", "INFO", "DEBUG"],
    )
    args = parser.parse_args()

    logging.basicConfig(level=getattr(logging, args.log_level))

    if args.projects_root:
        import os

        os.environ["AGENT_CONFIG_PROJECTS_ROOT"] = args.projects_root

    from agent_config_mcp.server import create_app

    app = create_app()

    try:
        import uvicorn
        from uvicorn import Config, Server
    except ImportError as exc:
        raise SystemExit("uvicorn required: pip install uvicorn") from exc

    log = logging.getLogger(__name__)
    socks: list[socket.socket] | None = None

    if args.host in ("0.0.0.0", "*"):
        try:
            socks = [_open_socket("0.0.0.0", args.port)]
            log.info("bound 0.0.0.0:%s", args.port)
        except OSError as exc:
            # Typical when Tailscale serve already owns the TS IP on this port.
            lan = _lan_ipv4()
            fallback = ["127.0.0.1"]
            if lan:
                fallback.append(lan)
            log.warning(
                "0.0.0.0:%s busy (%s); binding %s instead",
                args.port,
                exc,
                ", ".join(fallback),
            )
            socks = _bind_hosts(fallback, args.port)
    else:
        socks = _bind_hosts([args.host], args.port)

    bound = ", ".join(f"{s.getsockname()[0]}:{args.port}" for s in socks)
    log.info("Agent Config MCP: /mcp on %s", bound)

    config = Config(app, host=args.host, port=args.port, log_level=args.log_level.lower())
    server = Server(config)
    server.run(sockets=socks)


if __name__ == "__main__":
    main()
