"""
自定义MCP（Model Context Protocol）服务示例
这个示例展示了如何创建一个本地MCP服务
"""

import asyncio
from mcp.server import Server
from mcp.types import TextContent, ImageContent, Resource, LogMessage, Prompt, \
    PromptArgument, ResourceTemplate, ListPromptsResult, \
    ListResourcesResult, ReadResourceResult, \
    InitializeResult, ProgressCallback
from urllib.parse import urlparse
import json
from typing import AsyncIterator


class CustomMCPService:
    """
    自定义MCP服务类
    """
    def __init__(self):
        self.server = Server("custom-mcp-service")
        self.resources = {
            "local://files/docs.json": {
                "title": "Documentation",
                "description": "Sample documentation resource",
                "content": json.dumps({
                    "title": "Sample Documentation",
                    "sections": [
                        {"title": "Installation", "content": "To install, run pip install package"},
                        {"title": "Usage", "content": "To use, import and call methods"}
                    ]
                }, indent=2)
            },
            "local://data/users.json": {
                "title": "User Data",
                "description": "Sample user data resource",
                "content": json.dumps([
                    {"id": 1, "name": "Alice", "email": "alice@example.com"},
                    {"id": 2, "name": "Bob", "email": "bob@example.com"}
                ], indent=2)
            }
        }
        
        self.prompts = {
            "code-review": Prompt(
                description="Review code for best practices",
                arguments=[
                    PromptArgument(name="file_path", description="Path to the file to review"),
                    PromptArgument(name="review_type", description="Type of review (style, security, performance)")
                ]
            ),
            "documentation-help": Prompt(
                description="Get help with documentation",
                arguments=[
                    PromptArgument(name="topic", description="Topic to get help with")
                ]
            )
        }

    async def setup(self):
        """
        设置MCP服务端点
        """
        @self.server.list_resources()
        async def list_resources() -> ListResourcesResult:
            resources = [
                Resource(
                    uri=uri,
                    name=details["title"],
                    description=details["description"]
                )
                for uri, details in self.resources.items()
            ]
            return ListResourcesResult(resources=resources)

        @self.server.read_resource()
        async def read_resource(uri: str) -> ReadResourceResult:
            if uri in self.resources:
                content = self.resources[uri]["content"]
                return ReadResourceResult(contents=[
                    TextContent(
                        type="text",
                        text=content
                    )
                ])
            else:
                raise ValueError(f"Resource not found: {uri}")

        @self.server.list_prompts()
        async def list_prompts() -> ListPromptsResult:
            return ListPromptsResult(prompts=list(self.prompts.values()))

        @self.server.get_prompt()
        async def get_prompt(name: str, arguments: dict) -> list:
            if name not in self.prompts:
                raise ValueError(f"Prompt not found: {name}")
            
            # 根据提示名称和参数生成内容
            if name == "code-review":
                file_path = arguments.get("file_path", "unknown")
                review_type = arguments.get("review_type", "general")
                
                content = f"""Code Review for {file_path} ({review_type} review):

1. Code Style: Follow PEP 8 guidelines
2. Security: Check for vulnerabilities
3. Performance: Optimize critical sections
4. Readability: Add comments where needed
"""
                
            elif name == "documentation-help":
                topic = arguments.get("topic", "general")
                
                content = f"""Help with {topic}:

For more information, check the official documentation at:
- https://example.com/docs/{topic.replace(' ', '-')}
- Community forums: https://community.example.com

Common issues:
- Issue 1: Description and solution
- Issue 2: Description and solution
"""
            else:
                content = f"Default prompt response for {name} with arguments {arguments}"

            return [TextContent(type="text", text=content)]

    async def run_server(self):
        """
        运行MCP服务器
        """
        await self.setup()
        # 启动服务器（这通常会在后台运行）
        print("Custom MCP Service started!")
        print("Available resources:")
        for uri, details in self.resources.items():
            print(f"  - {uri}: {details['title']}")
        
        print("\nAvailable prompts:")
        for name, prompt in self.prompts.items():
            print(f"  - {name}: {prompt.description}")


async def run_custom_mcp_server():
    """
    启动自定义MCP服务的便捷函数
    """
    service = CustomMCPService()
    await service.run_server()


def create_mcp_client_example():
    """
    展示如何使用MCP客户端连接到自定义服务
    """
    # 注意：这是一个概念性示例
    # 实际使用时，你需要确保MCP服务器正在运行
    print("Example of connecting to custom MCP service:")
    print("""
from mcp.client import Client

async def example():
    client = Client("my-custom-service")
    await client.connect_stdio()  # 或其他连接方式
    
    # 列出资源
    resources = await client.list_resources()
    print("Available resources:", resources)
    
    # 读取特定资源
    content = await client.read_resource("local://files/docs.json")
    print("Resource content:", content)
    
    # 获取提示
    prompt_result = await client.get_prompt("code-review", {
        "file_path": "example.py",
        "review_type": "security"
    })
    print("Prompt result:", prompt_result)
    """)


if __name__ == "__main__":
    # 运行示例
    print("Setting up custom MCP service...")
    asyncio.run(run_custom_mcp_server())
    
    print("\n" + "="*50)
    print("MCP Client Usage Example:")
    create_mcp_client_example()