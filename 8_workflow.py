"""8 · workflow 之二：路由（routing）

一句话：先判断这条请求该由谁处理，再分发到不同分支。
跟 3_conditional_edge.py 是同一个套路，只是这里的「判据」不是手写的 score，
而是让模型自己先分类（分类结果被限制在 Literal 里）。

结构：
    START → classify → (category) ─→ tech  ─→ END
                                   ├→ after_sale → END
                                   └→ chat      → END

关键点：模型只在 classify 里「出主意」，跳哪条边是你的 route_fn 决定的 ——
所以这仍然是 workflow，不是 agent。

跑法：
    .venv/bin/python 8_workflow.py
"""
import os
from typing import Literal, TypedDict

from langchain_openai import ChatOpenAI
from langgraph.graph import StateGraph, START, END


# ---------- State ----------
class State(TypedDict):
    question: str
    category: str      # 分类结果，只允许三个值
    answer: str


model = ChatOpenAI(
    model="doubao-seed-2-1-lite-260915",
    base_url="https://ark.cn-beijing.volces.com/api/v3",
    api_key=os.environ.get("DOUBAO_API_KEY1"),
    temperature=0,
)

Category = Literal["tech", "after_sale", "chat"]   # 约束返回值集合


# ---------- 节点 1：分类 ----------
def classify(state: State):
    prompt = (
        "你是客服分流器。判断用户的问题属于哪一类，只回一个词：\n"
        "tech（技术问题/报错/怎么用）、after_sale（退款/换货/发票）、chat（其他闲聊）\n\n"
        f"用户问题：{state['question']}"
    )
    label = model.invoke(prompt).content.strip().strip("。.").lower()
    if label not in ("tech", "after_sale", "chat"):
        label = "chat"          # 兜底：认不出来就当闲聊
    return {"category": label}


# ---------- 三个分支节点：同一句话，不同的角色设定 ----------
def _handle(role: str):
    def node(state: State):
        reply = model.invoke(
            f"你是{role}。用两句话回答用户：{state['question']}"
        )
        return {"answer": reply.content}
    return node


# ---------- 路由函数：下一跳由这里决定 ----------
def route(state: State) -> Category:
    return state["category"]        # 返回值必须落在 Literal 里


# ---------- 建图 ----------
builder = StateGraph(State)
builder.add_node("classify", classify)
builder.add_node("tech", _handle("技术支持工程师"))
builder.add_node("after_sale", _handle("售后专员"))
builder.add_node("chat", _handle("客服助手"))

builder.add_edge(START, "classify")
builder.add_conditional_edges(
    "classify",
    route,
    {"tech": "tech", "after_sale": "after_sale", "chat": "chat"},   # path_map：画图用
)
builder.add_edge("tech", END)
builder.add_edge("after_sale", END)
builder.add_edge("chat", END)

graph = builder.compile()

# ---------- 运行：三个问题各走一条分支 ----------
for q in [
    "pip install 之后 import 报 ModuleNotFoundError 怎么办？",
    "我上周买的耳机想退货，流程是什么？",
    "你好呀，今天心情不错",
]:
    out = graph.invoke({"question": q, "category": "", "answer": ""})
    print(f"\nQ: {q}\n   分类: {out['category']}\n   A: {out['answer'][:80]}...")