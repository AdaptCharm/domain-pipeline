"""Command-line entrypoint for the MCP server."""

from __future__ import annotations

import argparse
import logging
import os
import sys

from oracle_apex_mcp import __version__
from oracle_apex_mcp.app import create_mcp
from oracle_apex_mcp.config import TransportMode, get_settings

logger = logging.getLogger("oracle_apex_mcp")


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="oracle-apex-mcp",
        description="Enterprise Oracle APEX MCP server (ORDS HTTP gateway)",
    )
    parser.add_argument(
        "--transport",
        choices=[mode.value for mode in TransportMode],
        default=os.environ.get("MCP_TRANSPORT", TransportMode.STDIO.value),
    )
    parser.add_argument("--host", default=os.environ.get("MCP_HOST", "127.0.0.1"))
    parser.add_argument("--port", type=int, default=int(os.environ.get("MCP_PORT", "8000")))
    parser.add_argument("--path", default=os.environ.get("MCP_PATH", "/mcp"))
    parser.add_argument(
        "--log-level",
        default=os.environ.get("LOG_LEVEL", "INFO"),
        choices=["DEBUG", "INFO", "WARNING", "ERROR"],
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> None:
    """CLI entrypoint used by ``python -m oracle_apex_mcp`` and the console script."""
    args = parse_args(argv)
    logging.basicConfig(
        level=getattr(logging, args.log_level),
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
        stream=sys.stderr,
    )

    # CLI overrides take precedence over env for process-local transport binding.
    os.environ["MCP_HOST"] = args.host
    os.environ["MCP_PORT"] = str(args.port)
    os.environ["MCP_PATH"] = args.path
    os.environ["MCP_TRANSPORT"] = args.transport

    try:
        settings = get_settings()
    except Exception as exc:
        logger.error("Configuration error: %s", exc)
        raise SystemExit(f"Configuration error: {exc}") from exc

    # Re-apply CLI overrides onto a settings-aware app (host/port/path on FastMCP ctor).
    settings = settings.model_copy(
        update={
            "mcp_host": args.host,
            "mcp_port": args.port,
            "mcp_path": args.path,
            "mcp_transport": TransportMode(args.transport),
        }
    )

    logger.info(
        "Starting oracle-apex-mcp %s (transport=%s, base=%s)",
        __version__,
        args.transport,
        settings.ords_base_url,
    )

    mcp = create_mcp(settings)
    transport = args.transport
    if transport == TransportMode.STDIO.value:
        mcp.run(transport="stdio")
    elif transport == TransportMode.STREAMABLE_HTTP.value:
        mcp.run(transport="streamable-http")
    elif transport == TransportMode.SSE.value:
        mcp.run(transport="sse", mount_path=args.path)
    else:
        raise SystemExit(f"Unsupported transport: {transport}")


if __name__ == "__main__":
    main()
