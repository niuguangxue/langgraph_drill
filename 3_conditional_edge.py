"""3 · 条件边（conditional edge）最小示例：按分数分流

结构：
    START → judge ──(score >= 60)──→ pass_node ──→ END
                   └─(否则)────────→ fail_node ──→ END

和 1、2 的对比：
    1_default_reducer.py / 2_custom_reducer.py 用的是 add_edge：下一步是写死的
    这里用 add_conditional_edges：下一步由路由函数读 state 现场决定

跑法：
    .venv/bin/python 3_condition_edge.py
"""
from typing import TypedDict, Literal

from langgraph.graph import StateGraph, START, END


class State(TypedDict):
    score: int      # 输入：分数
    result: str     # 输出：及格 / 不及格


def judge(state: State):
    """中间节点：不做判断，只是用来展示「先走节点、再按状态分流」。"""
    print("judge 看到的 score =", state["score"])
    return {}


def pass_node(state: State):
    return {"result": f"{state['score']} 分，及格"}


def fail_node(state: State):
    return {"result": f"{state['score']} 分，不及格"}


def route_after_judge(state: State) -> Literal["pass_node", "fail_node"]:
    """路由函数：只看 state，返回下一个节点的名字（字符串）。

    返回值必须和 add_node 时起的名字一致（"pass_node" / "fail_node"），
    否则 compile 出来的图会在运行时找不到节点。
    """
    if state["score"] >= 60:
        return "pass_node"
    return "fail_node"


# ---------- 建图 ----------
builder = StateGraph(State)
builder.add_node("judge", judge)
builder.add_node("pass_node", pass_node)
builder.add_node("fail_node", fail_node)

builder.add_edge(START, "judge")

# 条件边：不用指定目标节点，交给 route_after_judge 的返回值决定去哪
# builder.add_conditional_edges("judge", route_after_judge)
builder.add_conditional_edges(
    "judge",
    route_after_judge,
    {"pass_node": "pass_node", "fail_node": "fail_node"},   # ← 补这第三个参数
)

# 两条分支各自走到 END（也可以用 add_conditional_edges 的 path_map 参数写映射，这里直接返回节点名最简单）
builder.add_edge("pass_node", END)
builder.add_edge("fail_node", END)

graph = builder.compile()

# ---------- 运行：分别看两个分支 ----------
print("--- score=85 ---")
print(graph.invoke({"score": 85, "result": ""}))

print("--- score=45 ---")
print(graph.invoke({"score": 45, "result": ""}))

# 打印图结构：能看到 judge 到两个节点各有一条虚线/条件边
#display(Image(graph.get_graph(xray=True).draw_mermaid_png()))

png_bytes = graph.get_graph(xray=True).draw_mermaid_png()
with open("3_graph.png", "wb") as f:
    f.write(png_bytes)
print("已保存 3_graph.png")