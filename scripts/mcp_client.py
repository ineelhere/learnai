"""CLI MCP client that discovers tools and calls the calculator over HTTP.

Start ``scripts/mcp_server.py`` first, then override ``--url`` or ``--expression``
as needed. The client prints protocol, discovery, result, and error information.
"""

from __future__ import annotations

import argparse
import asyncio
import json

from mcp import Client


async def main(url: str, expression: str) -> None:
    """Connect to ``url``, discover its tools, and invoke ``calculate`` once."""
    async with Client(url) as client:
        tools = await client.list_tools()
        result = await client.call_tool("calculate", {"expression": expression})
        print(json.dumps({
            "protocol_version": client.protocol_version,
            "tools": [tool.name for tool in tools.tools],
            "result": result.structured_content,
            "is_error": result.is_error,
        }, indent=2, default=str))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--url", default="http://localhost:8000/mcp")
    parser.add_argument("--expression", default="(19 * 7) + 4")
    args = parser.parse_args()
    asyncio.run(main(args.url, args.expression))
