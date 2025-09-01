from fastmcp import Client, FastMCP
import asyncio


async def run():
    client = Client('http://127.0.0.1:8000/sse')
    async with client:
        tools = await client.list_tools()
        print(tools)
        tool = tools[0]
        result = await client.call_tool(tool.name,{'a': 1, 'b': 2})
        print(result)

if __name__ == "__main__":
    asyncio.run(run())