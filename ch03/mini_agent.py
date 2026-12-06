from calculator import calculator
from litellm import completion
from tool_definition import function_to_tool_definition
from tool_execution import tool_execution
from web_search import search_web


def simple_agent_loop(system_prompt, question):
    tools = [search_web, calculator]
    tool_box = {tool.__name__: tool for tool in tools}
    tool_definitions = [function_to_tool_definition(tool) for tool in tools]
    
    messages = [
        {"role":"system", "content":system_prompt},
        {"role":"user", "content":question},
    ]

    while True:
        response = completion(
            model="gpt-5-mini",
            messages=messages,
            tools=tool_definitions
        )

        assistant_message = response.choices[0].message

        if assistant_message.tool_calls:
            messages.append(assistant_message)
            for tool_call in assistant_message.tool_calls:
                tool_result = tool_execution(tool_box, tool_call)
                print(tool_result)
                messages.append({
                    "role":"tool",
                    "content": str(tool_result),
                    "tool_call_id": tool_call.id
                })
        else:
            return assistant_message.content

system_prompt = "You're a helpful assistant. Dont use your own tools. Only the provided here"
# query = "How many seats do the democrats secured in House of Representatives after last elections in november 2026"
# result = simple_agent_loop(system_prompt, query)
# print(result)
query = "What is 1234 / 2"
result = simple_agent_loop(system_prompt, query)
print(result)
