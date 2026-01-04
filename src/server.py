"""
Johnverter MCP Server - Main Entry Point

This server exposes Dart code generation tools to Claude Code via the Model Context Protocol (MCP).

Tools provided:
- 3 Response generation tools (DTO, Entity, Mapper)
- 3 Request generation tools (DTO, Entity, Bidirectional Mapper)
- 7 Service generation tools (complete Clean Architecture stack)
- 1 Complete stack generator (generates everything at once)

Total: 14 tools for generating Flutter Clean Architecture boilerplate
"""

import asyncio
import logging
from typing import Any, Dict

from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import Tool, TextContent

from src.tools.tool_definitions import ALL_TOOLS
from src.tools.tool_handlers import TOOL_HANDLERS

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("johnverter-mcp")

# Create MCP server instance
app = Server("johnverter-mcp-server")


@app.list_tools()
async def list_tools() -> list[Tool]:
    """List all available Johnverter code generation tools.

    This is called by Claude Code to discover what tools are available.
    """
    tools = []

    for tool_def in ALL_TOOLS:
        tool = Tool(
            name=tool_def["name"],
            description=tool_def["description"],
            inputSchema=tool_def["inputSchema"],
        )
        tools.append(tool)

    logger.info(f"Listed {len(tools)} tools")
    return tools


@app.call_tool()
async def call_tool(name: str, arguments: Dict[str, Any]) -> list[TextContent]:
    """Execute a tool and return the generated Dart code.

    Args:
        name: Tool name (e.g., "johnverter_generate_dto")
        arguments: Tool arguments as dictionary

    Returns:
        List containing a single TextContent with the generated code

    Raises:
        ValueError: If tool name is not recognized
        Exception: If code generation fails
    """
    logger.info(f"Tool called: {name}")
    logger.debug(f"Arguments: {arguments}")

    # Get handler for the tool
    handler = TOOL_HANDLERS.get(name)

    if not handler:
        error_msg = f"Unknown tool: {name}. Available tools: {', '.join(TOOL_HANDLERS.keys())}"
        logger.error(error_msg)
        raise ValueError(error_msg)

    try:
        # Execute the handler
        result = handler(arguments)

        logger.info(f"Tool {name} executed successfully, generated {len(result)} characters of code")

        # Return as TextContent
        return [TextContent(type="text", text=result)]

    except Exception as e:
        error_msg = f"Error executing tool {name}: {str(e)}"
        logger.error(error_msg, exc_info=True)
        # Return error as text content (Claude can see the error)
        return [TextContent(type="text", text=f"ERROR: {error_msg}")]


async def main():
    """Main entry point for the MCP server.

    Starts the server and handles stdio communication with Claude Code.
    """
    logger.info("Starting Johnverter MCP Server...")
    logger.info(f"Available tools: {len(ALL_TOOLS)}")

    # Run the server using stdio transport
    async with stdio_server() as (read_stream, write_stream):
        logger.info("Server started, waiting for requests...")
        await app.run(
            read_stream,
            write_stream,
            app.create_initialization_options()
        )


def run():
    """Synchronous wrapper to run the async server."""
    asyncio.run(main())


if __name__ == "__main__":
    run()
