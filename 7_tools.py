"""7 · 带工具调用的最小 LangGraph

结构（和 04_langgraph_basic.py 是同一张图，这里用 MessagesState 重写一遍）：

    START → chatbot ──(有 tool_calls)──→ tools ──→ chatbot ──(没有)──→ END

三个角色：
    model       bind_tools 后才知道有工具可用
    chatbot     节点：把 messages 交给模型
    tools       ToolNode：真正执行工具，把结果包成 ToolMessage 塞回 state
    tools_condition  路由器：最后一条消息带 tool_calls 就去 "tools"，否则 END

跑法：
    .venv/bin/python 7_tools.py
"""
import os

from langchain_core.tools import tool
from langchain_openai import ChatOpenAI
from langgraph.graph import StateGraph, MessagesState, START
from langgraph.prebuilt import ToolNode, tools_condition


# ---------- 1. 定义工具 ----------
# docstring 会作为工具描述发给模型，模型靠它判断什么时候该调用
@tool
def get_weather(city: str) -> str:
    """查询指定城市的天气。"""
    fake = {"北京": "晴，8~18℃，北风 3 级", "杭州": "小雨，12~19℃"}
    return fake.get(city, f"{city}：暂无数据")


# ---------- 2. 模型绑定工具 ----------
model = ChatOpenAI(
    model="doubao-seed-2-1-lite-260915",
    base_url="https://ark.cn-beijing.volces.com/api/v3",
    api_key=os.environ.get("DOUBAO_API_KEY1"),
    temperature=0,
).bind_tools([get_weather])     # 只告诉模型有这个工具，不执行


# ---------- 3. 节点 ----------
def chatbot(state: MessagesState):
    return {"messages": [model.invoke(state["messages"])]}


# ---------- 4. 建图 ----------
builder = StateGraph(MessagesState)
builder.add_node("chatbot", chatbot)
builder.add_node("tools", ToolNode([get_weather]))

builder.add_edge(START, "chatbot")
builder.add_conditional_edges("chatbot", tools_condition)   # 有 tool_calls → tools，否则 END
builder.add_edge("tools", "chatbot")                        # 工具结果回到模型，形成循环

graph = builder.compile()

# ---------- 5. 运行 ----------
out = graph.invoke({
    "messages": [{"role": "user", "content": "北京今天天气怎么样？"}]
})

print("=== 完整消息轨迹 ===")
for m in out["messages"]:
    print(f"[{type(m).__name__}]", getattr(m, "tool_calls", None) or m.content)

print("\n最终回答：", out["messages"][-1].content)