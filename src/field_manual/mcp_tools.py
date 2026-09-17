"""MCP calculator server construction and an in-process protocol demonstration.

Imports of the optional MCP package stay inside functions. This lets unrelated
pages import the project without paying startup cost or requiring an MCP transport.
"""

from __future__ import annotations

from typing import Any

from .agent import calculator


def build_server() -> Any:
    """Build the Case 11 server without starting a transport at import time.

    Returns:
        An MCP server exposing one narrow, documented ``calculate`` tool.
    """
    from mcp.server import MCPServer

    server = MCPServer("field-manual-calculator")

    @server.tool()
    def calculate(expression: str) -> dict[str, float | str]:
        """Safely calculate an arithmetic expression."""
        return calculator(expression)

    return server


async def inspect_in_process(expression: str) -> dict[str, object]:
    """Discover and invoke the calculator through MCP's protocol surface.

    The result includes protocol and discovered-schema data, making the protocol
    path visibly different from a direct Python function call.
    """
    from mcp import Client

    server = build_server()
    async with Client(server) as client:
        listing = await client.list_tools()
        result = await client.call_tool("calculate", {"expression": expression})
        return {
            "protocol_version": client.protocol_version,
            "discovered_tools": [
                {
                    "name": tool.name,
                    "description": tool.description,
                    "input_schema": tool.input_schema,
                }
                for tool in listing.tools
            ],
            "structured_result": result.structured_content,
            "is_error": result.is_error,
        }
