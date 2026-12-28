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
        response = chat(
            model="gpt-oss:20b",
            messages=history,
            tools=[get_build_status]
        )

        history.append(response.message)
        while response.message.tool_calls and round_count < max_rounds:
            round_count += 1
            for tool_call in response.message.tool_calls:
                if tool_call.function.name in available_functions:
                    print(f"Calling {tool_call.function.name} with arguments {tool_call.function.arguments}")
                    result = available_functions[tool_call.function.name](**tool_call.function.arguments)
                    history.append({'role': 'tool', 'tool_name': tool_call.function.name, 'content': str(result)})
            response = chat(
                model="gpt-oss:20b",
                messages=history,
                tools=[get_build_status])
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
