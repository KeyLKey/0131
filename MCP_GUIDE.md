# LangGraph与MCP（Model Context Protocol）集成指南

## 目录
1. [什么是MCP](#什么是mcp)
2. [在LangGraph中使用MCP服务](#在langgraph中使用mcp服务)
3. [创建自己的本地MCP服务](#创建自己的本地mcp服务)
4. [最佳实践](#最佳实践)

## 什么是MCP

Model Context Protocol (MCP) 是一个开放协议，允许AI模型和工具之间进行标准化通信。它提供了一种统一的方式来：
- 访问外部资源（如文件、数据库、API等）
- 执行操作
- 获取上下文信息

## 在LangGraph中使用MCP服务

### 1. 安装依赖

```bash
pip install langgraph langchain-mcp-adapters mcp
```

### 2. 基本MCP客户端设置

```python
from langchain_mcp_adapters.client import MCPClient

# 示例：连接到arxiv-mcp-server
client = MCPClient(
    command="uv",
    args=[
        "tool",
        "run",
        "arxiv-mcp-server",
        "--storage-path",
        "/path/to/paper/storage"
    ]
)
```

### 3. 在LangGraph节点中使用MCP

```python
from typing import Dict, List, TypedDict
from langgraph.graph import StateGraph, END

class AgentState(TypedDict):
    query: str
    context: str
    mcp_results: List[str]

def mcp_enhanced_node(state: AgentState):
    # 连接到MCP服务并获取数据
    client = get_mcp_client()  # 你的MCP客户端实例
    resources = client.list_resources()
    
    # 读取特定资源
    resource_content = client.read_resource("your-resource-uri")
    
    # 更新状态
    updated_state = state.copy()
    updated_state["context"] = resource_content
    updated_state["mcp_results"] = [resource_content]
    
    return updated_state
```

### 4. 完整的LangGraph示例

参考 `/workspace/mcp_example.py` 文件，其中展示了如何在LangGraph工作流中集成MCP服务。

## 创建自己的本地MCP服务

### 1. 基础MCP服务结构

```python
import asyncio
from mcp.server import Server
from mcp.types import TextContent, Resource, ListResourcesResult, ReadResourceResult

class CustomMCPService:
    def __init__(self):
        self.server = Server("my-custom-service")
        # 定义你的资源和服务
        self.resources = {}
    
    async def setup(self):
        # 配置服务端点
        @self.server.list_resources()
        async def list_resources() -> ListResourcesResult:
            # 返回可用资源列表
            pass
        
        @self.server.read_resource()
        async def read_resource(uri: str) -> ReadResourceResult:
            # 返回特定资源的内容
            pass
```

### 2. 定义资源和提示

```python
# 在你的MCP服务中定义资源
self.resources = {
    "local://docs/api-reference.json": {
        "title": "API Reference",
        "description": "Complete API documentation",
        "content": json.dumps({...})
    }
}

# 定义可执行的提示
from mcp.types import Prompt, PromptArgument

self.prompts = {
    "api-documentation": Prompt(
        description="Get API documentation",
        arguments=[
            PromptArgument(name="endpoint", description="API endpoint to document")
        ]
    )
}
```

### 3. 运行自定义MCP服务

参考 `/workspace/custom_mcp_service.py` 文件，该文件提供了完整的自定义MCP服务示例。

## 最佳实践

### 1. 错误处理

始终包含适当的错误处理机制：

```python
try:
    result = mcp_client.read_resource(uri)
except Exception as e:
    print(f"MCP call failed: {e}")
    # 提供回退方案
```

### 2. 异步操作

MCP操作通常是异步的，确保正确处理：

```python
import asyncio

async def mcp_operation():
    client = await connect_to_mcp_server()
    result = await client.list_resources()
    return result
```

### 3. 资源管理

适当地管理MCP客户端生命周期：

```python
# 使用上下文管理器或确保在适当时机关闭连接
async with MCPClient(...) as client:
    # 使用客户端
    pass
```

### 4. 状态设计

在LangGraph中设计良好的状态结构以容纳MCP数据：

```python
class AgentState(TypedDict):
    query: str
    context: str
    mcp_resources_accessed: List[str]  # 记录访问过的资源
    mcp_results: List[Dict]            # 存储MCP结果
    last_mcp_error: Optional[str]      # 记录最后的错误
```

## 参考资源

- [MCP官方文档](https://modelcontextprotocol.io/)
- [LangGraph文档](https://langchain-ai.github.io/langgraph/)
- [LangChain MCP适配器](https://pypi.org/project/langchain-mcp-adapters/)

## 运行示例

要运行提供的示例，请执行以下命令：

```bash
# 运行LangGraph与MCP集成示例
python mcp_example.py

# 查看自定义MCP服务示例
python custom_mcp_service.py

# 运行完整的集成示例
python langgraph_mcp_integration.py
```

这些示例文件位于 `/workspace/` 目录下，包含了详细的注释和实现细节。