"""5 · 在图里调用大模型的最小示例

结构：
    START → ask_llm → END

要学的就一件事：节点里怎么调模型。state 里放一个 messages 列表，
节点把它交给模型，模型回的那条消息再追加回 messages。

（对比 04：那边用 MessagesState + 工具；这里只要最朴素的「一问一答」。）

跑法：
    .venv/bin/python 5_llm.py
"""
import os
from typing import TypedDict, Annotated

from langchain_openai import ChatOpenAI
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from langgraph.graph import MessagesState
from langgraph.checkpoint.memory import InMemorySaver



# class State(TypedDict):
#     # 用 add_messages 作 reducer：节点返回新消息时是「追加」，不是覆盖
#     messages: Annotated[list, add_messages]


model = ChatOpenAI(
    model="doubao-seed-2-1-lite-260915",
    base_url="https://ark.cn-beijing.volces.com/api/v3",
    api_key=os.environ.get("DOUBAO_API_KEY1"),
    temperature=0,
)


def ask_llm(state: MessagesState):
    """一个节点 = 调一次模型。"""
    reply = model.invoke(state["messages"])   # 把现有全部消息交给模型
    return {"messages": [reply]}              # 返回增量，add_messages 会追加


builder = StateGraph(MessagesState)
builder.add_node("ask_llm", ask_llm)
builder.add_edge(START, "ask_llm")
builder.add_edge("ask_llm", END)

graph = builder.compile(checkpointer=InMemorySaver())

cfg = {"configurable": {"thread_id": "对话A"}}
out = graph.invoke({"messages": [{"role": "user", "content": "我叫阿牛"}]}, cfg)
print("模型回答：", out["messages"][-1].content)
print("state 里共", len(out["messages"]), "条消息")   # HumanMessage + AIMessage = 2

out = graph.invoke({"messages": [{"role": "user", "content": "我是谁"}]}, cfg)
print("模型回答：", out["messages"][-1].content)
print("state 里共", len(out["messages"]), "条消息") 