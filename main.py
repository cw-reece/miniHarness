import ollama
from ollama import chat

from tools import get_build_status


def ask_chat(prompt: str) -> str:
    history = [{
        "role": "system",
        "content": "behave as a concise Python programming tutor that provides hints rather than complete solutions."
    }, {
        "role": "user",
        "content": prompt
    }]
    permitted_functions = {'get_build_status'}
    available_functions = {'get_build_status': get_build_status}
    tools=[]
    for item,value in available_functions.items():
        if item in permitted_functions:
            tools.append(value)

    max_rounds = 3
    while prompt != "exit":
        round_count = 0
        try:
            response = chat(
                model="gpt-oss:20b",
                messages=history,
                tools=tools
            )
        except ollama.ResponseError as e:
            return f"API error: {e.error} (status: {e.status_code})"

        history.append(response.message)
        while response.message.tool_calls and round_count < max_rounds:
            round_count += 1
            for tool_call in response.message.tool_calls:
                if tool_call.function.name in available_functions and tool_call.function.name in permitted_functions:
                    print(f"Calling {tool_call.function.name} with arguments {tool_call.function.arguments}")
                    try:
                        result = str(available_functions[tool_call.function.name]( **tool_call.function.arguments))

                    except Exception as err:
                        result = f"Tool execution failed ({type(err).__name__}): {err}"
                        print(result)
                elif tool_call.function.name in available_functions and tool_call.function.name not in permitted_functions:
                    result = 'tool call not permitted'
                    print(f"Permission denied: {tool_call.function.name}")
                else:
                    result = 'Unknown tool'
                history.append({'role': 'tool', 'tool_name': tool_call.function.name, 'content': result})
            try:
                response = chat(
                    model="gpt-oss:20b",
                    messages=history,
                    tools=tools
                )
            except ollama.ResponseError as e:
                return f"API error: {e.error} (status: {e.status_code})"

            history.append(response.message)

        if response.message.tool_calls:
            return "max call limit has been reached"

        print(response.message.content)

        print("whats next?")
        prompt = input()
        history.append({
            "role": "user",
            "content": prompt
        })
    return "thanks for playing"


if __name__ == "__main__":
    print("what would you like to know?")
    text = input()
    print(ask_chat(text))
