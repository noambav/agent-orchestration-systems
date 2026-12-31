llm_with_tools = llm.bind_tools([find_course])
messages = [HumanMessage(question)]

reply = llm_with_tools.invoke(messages)
messages.append(reply)
for call in reply.tool_calls:
    result = find_course.invoke(call["args"])
    messages.append(
        ToolMessage(str(result), tool_call_id=call["id"])
    )

print(llm_with_tools.invoke(messages).content)
