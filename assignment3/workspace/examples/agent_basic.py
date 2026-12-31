from langchain.agents import create_agent

agent = create_agent(
    model=llm,
    tools=[find_course],
    system_prompt="Answer only from the course catalog.",
)
result = agent.invoke(
    {"messages": [{"role": "user", "content": question}]}
)
print(result["messages"][-1].content)
