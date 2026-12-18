
from typing import TypedDict, Annotated
from langgraph.constants import END, START
from langgraph.graph import StateGraph

# state
# 自定义reducer
def add(old, new):
    return old + new

class DefaultReducer(TypedDict):
    count: int
    nodes: Annotated[list[str], add]

# node
def node_1(state: DefaultReducer):
    print("node_1 state:", state)
    return {
            "count": state["count"] + 1, 
            "nodes": ["node_1"]
        }

def node_2(state: DefaultReducer):
    print("node_2 state:", state)
    return {
            "count": state["count"] + 1, 
            "nodes": ["node_2"]
        }

# edge链接node，形成graph
builder = StateGraph(DefaultReducer)
builder.add_node("node_1", node_1)
builder.add_node("node_2", node_2)

builder.add_edge(START, "node_1")
builder.add_edge("node_1", "node_2")
builder.add_edge("node_2", END)

graph = builder.compile()

result = graph.invoke({"count": 0, "nodes": []})

# 调用graph
print("result:", result)

