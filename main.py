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

    available_functions = {'get_build_status': get_build_status}
    max_rounds = 3
    while prompt != "exit":
        round_count = 0
        try:
            response = chat(
                model="gpt-oss:20b",
                messages=history,
                tools=[get_build_status]
            )
        except ollama.ResponseError as e:
            return f"API error: {e.error} (status: {e.status_code})"

        history.append(response.message)
        while response.message.tool_calls and round_count < max_rounds:
            round_count += 1
            for tool_call in response.message.tool_calls:
                if tool_call.function.name in available_functions:
                    print(f"Calling {tool_call.function.name} with arguments {tool_call.function.arguments}")
                    try:
                        result = str(available_functions[tool_call.function.name]( **tool_call.function.arguments))

                    except Exception as err:
                        result = f"Tool execution failed ({type(err).__name__}): {err}"
                        print(result)
                else:
                    result = 'Unknown tool'
                history.append({'role': 'tool', 'tool_name': tool_call.function.name, 'content': result})
            try:
                response = chat(
                    model="gpt-oss:20b",
                    messages=history,
                    tools=[get_build_status]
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
