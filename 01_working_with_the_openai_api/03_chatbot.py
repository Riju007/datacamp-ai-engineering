from typing import Final
from pprint import pprint
import sys
from openai import OpenAI


from datacamp_ai_engineering.provider_config import get_provider_settings

settings = get_provider_settings("groq")

BASE_URL: Final[str] = settings.base_url
API_KEY: Final[str] = settings.api_key
MODEL: Final[str] = settings.model


client: OpenAI = OpenAI(base_url=BASE_URL, api_key=API_KEY)

messages: list[dict[str, str]] = [
    {
        "role": "system",
        "content": """
            You are a expert in python programming. Your job is to help people to understand python
            you will give clear concise answer with bulleted points.
            Maximum five bulleted points:
            Example Answer:
            - point 1
            - point 2
            - point 3
            - point 4
            - point 5
        """,
    },
    {"role": "user", "content": "What is python function?"},
    {
        "role": "assistant",
        "content": "Function in python is a reusable component which can be reused and organize code properly.",
    },
]


print("""
    ====================================
        PYTHON STUDY ASSISTANT
    ====================================
""")
while True:
    command: str = input(">> ").strip().lower()
    if command == "exit":
        print("Goodbye!")
        pprint(messages, indent=4, width=120)
        sys.exit()
    if command == "":
        print("Please provide your input!")
    else:
        user_input_dict: dict = {"role": "user", "content": command}
        messages.append(user_input_dict)

        response = client.chat.completions.create(
            model=MODEL, messages=messages, max_completion_tokens=2300
        )
        response_message: str = response.choices[0].message.content
        print(f"AI Response: {response_message}")
        api_response_dict: dict = {
            "role": "assistant",
            "content": response_message,
        }
        messages.append(api_response_dict)
        # user_input_dict.clear()
        # api_response_dict.clear()
