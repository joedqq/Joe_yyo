"""
FastMCP quickstart example.

cd to the `examples/snippets/clients` directory and run:
    uv run server fastmcp_quickstart stdio
"""
import os
from urllib.parse import quote
import requests

from mcp.server.fastmcp import FastMCP

# Create an MCP server
mcp = FastMCP("Demo")
api_key = os.getenv("weather_key")


# Add an addition tool
@mcp.tool()
def add(a: int, b: int) -> int:
    """Add two numbers"""
    return a + b


@mcp.tool()
def get_weather(city: str):
    """获取天气"""

    url = f"https://api.seniverse.com/v3/weather/now.json?key={api_key}&location={city}&language=zh-Hans&unit=c"
    try:
        response = requests.get(url)
        if response.status_code == 200:
            return response.json()
        else:
            return f"获取天气信息失败，状态码: {response.status_code}, 响应: {response.text}"
    except Exception as e:
        return f"请求天气信息时出错: {str(e)}"


# Add a dynamic greeting resource
@mcp.resource("greeting://{name}")
def get_greeting(name: str) -> str:
    """Get a personalized greeting"""
    return f"Hello, {name}!"


# Add a prompt
@mcp.prompt()
def greet_user(name: str, style: str = "friendly") -> str:
    """Generate a greeting prompt"""
    styles = {
        "friendly": "Please write a warm, friendly greeting",
        "formal": "Please write a formal, professional greeting",
        "casual": "Please write a casual, relaxed greeting",
    }

    return f"{styles.get(style, styles['friendly'])} for someone named {name}."


if __name__ == "__main__":
    # Run the server with stdio interface
    # mcp.settings.host = "0.0.0.0"
    mcp.run(transport="sse")
