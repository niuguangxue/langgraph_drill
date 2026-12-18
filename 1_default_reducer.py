
from typing import TypedDict
from langgraph.constants import END, START
from langgraph.graph import StateGraph

# state
# 默认reducer会覆盖数据
class DefaultReducer(TypedDict):
    val: str

# node
def node_1(state: DefaultReducer):
    print("node_1 state:", state)
    return {
        "val": "node_1"
    }

def node_2(state: DefaultReducer):
    print("node_2 state:", state)
    return {
        "val": "node_2"
    }


# edge链接node，形成graph
builder = StateGraph(DefaultReducer)
builder.add_node("node_1", node_1)
builder.add_node("node_2", node_2)

builder.add_edge(START, "node_1")
builder.add_edge("node_1", "node_2")
builder.add_edge("node_2", END)

graph = builder.compile()

result = graph.invoke({"val": "start"})

# 调用graph
print("result:", result)

