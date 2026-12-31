from langchain.messages import HumanMessage, SystemMessage
from langchain_openai import ChatOpenAI

llm = ChatOpenAI(model="gpt-5.4-mini")
messages = [
    SystemMessage("Answer in one short sentence."),
    HumanMessage(question),
]
reply = llm.invoke(messages)
print(type(reply).__name__)
print(reply.content)
