agent = create_agent(
    model=llm,
    tools=[find_course],
    checkpointer=MemorySaver(),
    middleware=[ModelCallLimitMiddleware(run_limit=5)],
)
student = {"configurable": {"thread_id": "student-1"}}
for text in (question, "ומה שם הקורס הזה?"):
    message = {"role": "user", "content": text}
    result = agent.invoke({"messages": [message]}, student)
print(result["messages"][-1].content)
