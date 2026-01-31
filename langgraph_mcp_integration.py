"""
LangGraph与MCP服务集成的完整示例
展示如何在LangGraph工作流中使用MCP服务
"""

from typing import Dict, List, TypedDict, Annotated
from langgraph.graph import StateGraph, END
from langchain_core.tools import tool
import asyncio
from mcp.client import Client
import json


class AgentState(TypedDict):
    """定义代理状态"""
    query: str
    context: str
    response: str
    mcp_resources: List[str]
    mcp_results: List[Dict]


async def connect_to_mcp_server():
    """
    连接到MCP服务器的辅助函数
    注意：这只是一个概念示例，实际实现需要运行中的MCP服务
    """
    try:
        # 这里假设有一个运行中的MCP服务
        # 实际使用时，需要根据你的MCP服务配置连接参数
        client = Client("example-mcp-server")
        # 连接方法取决于MCP服务的启动方式
        # await client.connect_stdio()  # 通过stdio连接
        # await client.connect_tcp("localhost", 8080)  # TCP连接
        return client
    except Exception as e:
        print(f"Could not connect to MCP server: {e}")
        return None


async def search_with_mcp(state: AgentState) -> AgentState:
    """
    使用MCP服务进行搜索的节点
    """
    print(f"Using MCP to search for: {state['query']}")
    
    # 尝试连接到MCP服务
    client = await connect_to_mcp_server()
    
    if client:
        try:
            # 示例：列出可用资源
            resources = await client.list_resources()
            print(f"Available resources: {[res.uri for res in resources.resources]}")
            
            # 示例：读取特定资源（如果存在）
            # 这里我们假设有一个相关的资源
            sample_resource_uri = "local://files/docs.json"  # 这应该替换为实际存在的资源
            
            # 收集MCP结果
            mcp_results = []
            
            # 添加一些模拟数据，因为在当前环境中可能没有运行的MCP服务
            simulated_data = {
                "query": state['query'],
                "results": [
                    f"Result 1 related to {state['query']}",
                    f"Result 2 related to {state['query']}", 
                    f"Result 3 related to {state['query']}"
                ],
                "source": "simulated_mcp_service"
            }
            
            mcp_results.append(simulated_data)
            
            # 更新状态
            updated_state = state.copy()
            updated_state["context"] = f"Found information related to '{state['query']}' via MCP service"
            updated_state["mcp_results"] = mcp_results
            updated_state["mcp_resources"] = [sample_resource_uri] if sample_resource_uri else []
            
            return updated_state
            
        except Exception as e:
            print(f"MCP operation failed: {e}")
            # 返回带错误信息的状态
            updated_state = state.copy()
            updated_state["context"] = f"Error querying MCP service: {str(e)}"
            updated_state["mcp_results"] = [{"error": str(e)}]
            updated_state["mcp_resources"] = []
            return updated_state
    else:
        # 如果无法连接到MCP服务，使用模拟数据
        print("Using simulated MCP results (no connection to MCP server)")
        simulated_data = {
            "query": state['query'],
            "results": [
                f"Simulated result 1 for {state['query']}",
                f"Simulated result 2 for {state['query']}",
                f"Simulated result 3 for {state['query']}"
            ],
            "source": "simulated_fallback"
        }
        
        updated_state = state.copy()
        updated_state["context"] = f"Simulated search results for '{state['query']}'"
        updated_state["mcp_results"] = [simulated_data]
        updated_state["mcp_resources"] = ["simulated://resource"]
        
        return updated_state


def process_results(state: AgentState) -> AgentState:
    """
    处理MCP结果并生成最终响应的节点
    """
    print("Processing MCP results...")
    
    # 从MCP结果构建响应
    mcp_results_summary = []
    for result in state.get('mcp_results', []):
        if 'error' in result:
            mcp_results_summary.append(f"Error: {result['error']}")
        else:
            mcp_results_summary.append(f"Results: {', '.join(result.get('results', []))}")
    
    response = f"I processed your query '{state['query']}' and found the following information:\n\n"
    response += f"Context from MCP: {state['context']}\n\n"
    response += f"MCP Results Summary: {'; '.join(mcp_results_summary)}\n\n"
    response += f"Accessed MCP Resources: {', '.join(state.get('mcp_resources', []))}"
    
    updated_state = state.copy()
    updated_state["response"] = response
    
    return updated_state


def create_langgraph_with_mcp():
    """
    创建集成MCP服务的LangGraph工作流
    """
    print("Creating LangGraph with MCP integration...")
    
    # 创建状态图
    workflow = StateGraph(AgentState)
    
    # 添加节点
    workflow.add_node("mcp_search", lambda state: asyncio.run(search_with_mcp(state)))
    workflow.add_node("process_results", process_results)
    
    # 设置入口点
    workflow.set_entry_point("mcp_search")
    
    # 添加边
    workflow.add_edge("mcp_search", "process_results")
    workflow.add_edge("process_results", END)
    
    # 编译图
    app = workflow.compile()
    
    return app


async def run_example():
    """
    运行LangGraph与MCP集成的示例
    """
    print("Starting LangGraph with MCP integration example...")
    
    # 创建应用
    app = create_langgraph_with_mcp()
    
    # 定义初始状态
    initial_state = {
        "query": "machine learning best practices",
        "context": "",
        "response": "",
        "mcp_resources": [],
        "mcp_results": []
    }
    
    print(f"Initial state: {json.dumps(initial_state, indent=2)}")
    
    # 执行工作流
    final_state = await asyncio.get_event_loop().run_in_executor(
        None, 
        lambda: app.invoke(initial_state)
    )
    
    print("\nFinal state:")
    print(f"Query: {final_state['query']}")
    print(f"Context: {final_state['context']}")
    print(f"Response: {final_state['response']}")
    print(f"MCP Resources: {final_state['mcp_resources']}")
    print(f"MCP Results: {json.dumps(final_state['mcp_results'], indent=2)}")


def run_sync_example():
    """
    同步运行示例的包装函数
    """
    asyncio.run(run_example())


if __name__ == "__main__":
    run_sync_example()