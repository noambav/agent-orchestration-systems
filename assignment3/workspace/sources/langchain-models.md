# LangChain: Models

Source id: `langchain-models`
Level: `building_blocks`
Documentation page. Describe it in your own words; do not copy paragraphs.

## Facts

- `bind_tools` makes tools available to a chat model.
- The model's reply holds a request to run a tool. When the model is used without an agent, running the tool and returning the result is up to the developer.
- Each `ToolMessage` has a `tool_call_id` that matches the original call, so the model can connect a result to its request.
- Integrations usually retry network errors, rate limits (429) and server errors automatically. Errors such as 401 are not retried.

## Limits and responsibilities

- A retry repeats a failed request. It does not check whether an answer is correct.
