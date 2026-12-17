# LangGraph 入门

LangGraph 是 LangChain 团队的低层编排框架：用「图」描述有状态的多步流程。和链（Chain）相比，它多了分支、循环和可持久化的状态。

![LangGraph 核心概念](./langgraph-overview.png)

核心概念只有四个：

- **State**：贯穿整次运行的类型化字典。字段用 `Annotated[类型, reducer]` 指定合并方式，默认覆盖，配 `operator.add` 则追加。
- **Node**：一个普通函数。入参是 state，返回值是「增量」dict。
- **Edge**：`add_edge` 固定下一步；`add_conditional_edges` 用路由函数读 state 决定走哪条边，连回前面的节点就形成循环。
- **compile()**：把 builder 编译成可执行图，之后用 `invoke()` 或 `stream()` 运行；挂上 checkpointer 后按 `thread_id` 存档，可接着上次的 state 继续跑。

典型流程：`StateGraph(State)` 建图 → `add_node` 加节点 → `add_edge` / `add_conditional_edges` 连边 → `compile()` 编译 → `invoke(initial_state)` 运行。

适合场景：工具调用循环（ReAct）、带质检重试的流水线、需要暂停或恢复的长任务。