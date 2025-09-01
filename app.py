"""
用户 client
    调用大语言模型： openai client
    调用 mcp 服务器： mcp client

"""
import json
import os
from fastmcp import Client
from openai import OpenAI
import asyncio

api_key = os.getenv(
    "A_LI_YUN"
)


class UserClient:
    def __init__(self, openai_api_key=api_key, mcp_server_url='http://127.0.0.1:8000/sse',
                 model='qwen-turbo'):
        self.mcp_client = Client(mcp_server_url)
        self.openai_client = OpenAI(
            base_url="https://dashscope.aliyuncs.com/compatible-mode/v1",
            api_key=openai_api_key,
        )
        self.messages = [
            {
                "role": "system",
                "content": "你是一个ai小助手，你需要借助工具，回答用户的问题"
            }
        ]
        self.model = model
        self.tools = []

    # 拿取工具
    async def get_tools(self):
        tools = await self.mcp_client.list_tools()
        self.tools = [
            {
                "type": "function",
                "function": {
                    "name": tool.name,
                    "description": tool.description,
                    "parameters": tool.inputSchema,
                }

            }
            for tool in tools
        ]
        return tools

    # 修改 chat 方法中的工具调用结果处理部分
    async def chat(self, messages: list[dict]):
        if not self.tools:
            await self.get_tools()

        response = self.openai_client.chat.completions.create(
            model=self.model,
            messages=messages,
            tools=self.tools,
        )

        if response.choices[0].finish_reason != "tool_calls":
            return response.choices[0].message

        # 执行工具
        tool_calls = response.choices[0].message.tool_calls
        messages.append(response.choices[0].message)  # 添加原始助手消息

        for tool_call in tool_calls:
            result = await self.mcp_client.call_tool(
                tool_call.function.name,
                json.loads(tool_call.function.arguments)
            )

            # 处理 CallToolResult 对象，提取实际内容
            content = ""
            if hasattr(result, 'content'):  # 如果有 content 属性
                content = str(result.content)
            elif hasattr(result, 'to_dict'):  # 如果有 to_dict 方法
                content = json.dumps(result.to_dict())
            else:  # 否则尝试转换为字符串
                content = str(result)

            # 正确添加工具调用结果
            messages.append({
                "role": "tool",
                "name": tool_call.function.name,
                "content": content,
                "tool_call_id": tool_call.id
            })

        # 继续对话，让模型基于工具调用结果生成回复
        return await self.chat(messages)

    async def loop(self):
        while True:
            async with self.mcp_client:
                question = input("请输入：")
                response = await self.chat([
                    {
                        "role": "user",
                        "content": question
                    }
                ])
                print(f"AI: {response.content}")


async def main():
    user_client = UserClient(
        openai_api_key=api_key,
        mcp_server_url="http://127.0.0.1:8000/sse",
    )
    await user_client.loop()


if __name__ == '__main__':
    asyncio.run(main())
