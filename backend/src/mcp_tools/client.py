"""Load MCP tools as LangChain tools. MCP_URL set -> connect over HTTP, else spawn the server over stdio."""
import sys

from langchain_mcp_adapters.client import MultiServerMCPClient

from src.config import MCP_URL


async def load_mcp_tools() -> dict:
    """Return {tool_name: tool}."""
    conn = ({"url": MCP_URL, "transport": "streamable_http"} if MCP_URL else
            {"command": sys.executable, "args": ["-m", "src.mcp_tools.server", "stdio"], "transport": "stdio"})
    tools = await MultiServerMCPClient({"bagwati": conn}).get_tools()
    return {t.name: t for t in tools}
