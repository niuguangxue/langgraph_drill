"""9 · 子图嵌套（subgraph）

一句话：编译好的图本身就能当一个节点用。
写大项目时没人画一个 50 节点的巨型图，都是拆成若干子图，父图里只看到几个方块。

本例：一个「公众号发稿」流程，把写作环节拆成子图

    父图：START → pick_topic → [写作子图] → review ─(通过)→ publish → END
                                              └(打回)→ [写作子图]

    写作子图：START → draft → polish → END

两种接法，本例用第一种：

  ① 直接塞（推荐）：父图 state 和子图 state 的字段同名同类型时，
     add_node("writing", sub_graph) 就完事。父子共用一份 state，字段自动对上。

  ② 包一层节点：父子 state 结构不同时，自己写个函数做入参/出参的翻译
       def call_sub(state):
           sub_out = sub_graph.invoke({"topic": state["topic"], ...})
           return {"draft": sub_out["draft"]}

跑法：
    .venv/bin/python 9_subgraph.py
"""
import re
from typing import TypedDict

from langgraph.graph import StateGraph, START, END


# ---------- 父子共用的 State ----------
class State(TypedDict):
    topic: str        # 选题
    draft: str        # 初稿
    polished: str     # 润色稿
    review_note: str  # 审核意见
    published: bool   # 是否已发布


# =========================================================
# 子图：写作（draft → polish）
# =========================================================
def draft(state: State):
    """假装生成初稿：这里本来是 model.invoke(...)"""
    text = f"【初稿】关于「{state['topic']}」，本文从背景、现状、趋势三方面展开……"
    return {"draft": text}


def polish(state: State):
    """假装润色：去掉「初稿」标记，补一句结尾"""
    text = re.sub(r"【初稿】", "", state["draft"])
    return {"polished": text + " 总而言之，值得持续关注。"}


sub_builder = StateGraph(State)
sub_builder.add_node("draft", draft)
sub_builder.add_node("polish", polish)
sub_builder.add_edge(START, "draft")
sub_builder.add_edge("draft", "polish")
sub_builder.add_edge("polish", END)

writing_graph = sub_builder.compile()      # ← 编译后就是一个可当节点用的东西


# =========================================================
# 父图
# =========================================================
def pick_topic(state: State):
    print("  [父图] pick_topic")
    return {"topic": state.get("topic") or "LangGraph 为什么值得学"}


def review(state: State):
    print("  [父图] review")
    ok = len(state["polished"]) > 30       # 假装审核：字数够就过
    return {"review_note": "通过" if ok else "内容太短，重写", "published": ok}


def publish(state: State):
    print("  [父图] publish")
    print("  → 已发布：", state["polished"][:40], "...")
    return {}


def route_after_review(state: State):
    return "publish" if state["published"] else "writing"   # 打回重写


parent = StateGraph(State)
parent.add_node("pick_topic", pick_topic)
parent.add_node("writing", writing_graph)    # ★ 子图直接当节点
parent.add_node("review", review)
parent.add_node("publish", publish)

parent.add_edge(START, "pick_topic")
parent.add_edge("pick_topic", "writing")
parent.add_edge("writing", "review")
parent.add_conditional_edges("review", route_after_review, {"publish": "publish", "writing": "writing"})
parent.add_edge("publish", END)

graph = parent.compile()


# ---------- 跑一遍，看节点执行顺序 ----------
print("=== 执行过程 ===")
out = graph.invoke({})

print("\n=== 最终 state ===")
for k, v in out.items():
    print(f"{k}: {v}")

print("\n=== 子图单独也能跑（它是个独立 Graph） ===")
print(writing_graph.invoke({"topic": "独立调用子图"}))


# 打印图结构：能看到 judge 到两个节点各有一条虚线/条件边
png_bytes = graph.get_graph(xray=True).draw_mermaid_png()
with open("9_graph.png", "wb") as f:
    f.write(png_bytes)
print("已保存 9_graph.png")