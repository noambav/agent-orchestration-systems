def route(state: State) -> str:
    return "answer" if state["course"] else "not_found"

builder = StateGraph(State)
for node in (search, answer, not_found):
    builder.add_node(node.__name__, node)
builder.add_edge(START, "search")
builder.add_conditional_edges("search", route)
builder.add_edge("answer", END)
builder.add_edge("not_found", END)
graph = builder.compile()

for course_id in ("AI101", "XX999"):
    print(graph.invoke({"course_id": course_id})["answer"])
