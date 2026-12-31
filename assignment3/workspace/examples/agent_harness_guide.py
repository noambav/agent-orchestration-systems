from deepagents import create_deep_agent
from deepagents.backends import FilesystemBackend

agent = create_deep_agent(
    model=llm,
    tools=[find_course],
    skills=["/skills/"],
    backend=FilesystemBackend(
        root_dir="workspace", virtual_mode=True
    ),
)
task = "Write a study guide for AI101 to /guide.md"
agent.invoke({"messages": [HumanMessage(task)]})
