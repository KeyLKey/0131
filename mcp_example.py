"""
LangGraph with MCP (Model Context Protocol) Services Example
"""

from typing import Dict, List, TypedDict, Annotated
import operator
from langgraph.graph import StateGraph, END
from langchain_mcp_adapters.client import MultiServerMCPClient
from langchain_core.tools import tool


class AgentState(TypedDict):
    """状态定义"""
    query: str
    context: str
    response: str
    mcp_results: List[str]


def create_mcp_client():
    """
    创建MCP客户端
    注意：这里我们使用一个模拟的服务，实际部署时需要运行真实的MCP服务
    """
    try:
        # 示例：连接到arxiv-mcp-server
        # 注意：MultiServerMCPClient的构造函数可能有所不同
        # 实际使用时需要根据API文档调整
        client = MultiServerMCPClient()
        return client
    except Exception as e:
        print(f"MCP Client initialization failed: {e}")
        # 如果无法初始化真实客户端，则返回None以使用模拟功能
        return None


def search_papers_node(state: AgentState):
    """
    使用MCP服务搜索论文
    """
    print("Searching papers via MCP service...")
    
    # 模拟MCP调用 - 在实际环境中，这会连接到真正的MCP服务
    mcp_client = create_mcp_client()
    
    if mcp_client:
        try:
            # 这里是MCP调用的示例（注释掉因为可能没有实际服务）
            # result = mcp_client.read_resource("arxiv://search?q=langgraph")
            # 实际实现可能不同，取决于具体的MCP服务器
            simulated_result = f"Simulated search results for: {state['query']}"
        except Exception as e:
            print(f"MCP call failed: {e}")
            simulated_result = f"Fallback search results for: {state['query']}"
    else:
        simulated_result = f"Fallback search results for: {state['query']}"
    
    # 更新状态
    updated_state = state.copy()
    updated_state["context"] = simulated_result
    updated_state["mcp_results"] = [simulated_result]
    
    return updated_state


def generate_response_node(state: AgentState):
    """
    生成响应节点
    """
    print("Generating response...")
    
    # 基于查询和上下文生成响应
    response = f"Based on your query '{state['query']}' and context '{state['context']}', here is the information:"
    response += f"\n\nMCP Results: {', '.join(state.get('mcp_results', []))}"
    
    updated_state = state.copy()
    updated_state["response"] = response
    
    return updated_state


def route_after_search(state: AgentState):
    """
    决定下一步的路由函数
    """
    if state.get("context"):
        return "generate_response"
    else:
        return "search_papers"


def main():
    """
    主函数 - 构建和运行LangGraph流程
    """
    print("Creating LangGraph workflow with MCP integration...")
    
    # 创建状态图
    workflow = StateGraph(AgentState)
    
    # 添加节点
    workflow.add_node("search_papers", search_papers_node)
    workflow.add_node("generate_response", generate_response_node)
    
    # 设置入口点
    workflow.set_entry_point("search_papers")
    
    # 添加边
    workflow.add_edge("search_papers", "generate_response")
    workflow.add_edge("generate_response", END)
    
    # 编译图
    app = workflow.compile()
    
    # 测试运行
    initial_state = {
        "query": "langgraph tutorial",
        "context": "",
        "response": "",
        "mcp_results": []
    }
    
    print(f"Running workflow with initial state: {initial_state}")
    
    final_state = app.invoke(initial_state)
    
    print("\nFinal state:")
    print(f"Query: {final_state['query']}")
    print(f"Context: {final_state['context']}")
    print(f"Response: {final_state['response']}")
    print(f"MCP Results: {final_state['mcp_results']}")


if __name__ == "__main__":
    main()