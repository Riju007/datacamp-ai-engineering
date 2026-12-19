from typing import Final

# from typing import Iterable
from openai import OpenAI, OpenAIError
from openai.types.chat.chat_completion import ChatCompletion
from datacamp_ai_engineering.provider_config import (
    get_provider_settings,
    ProviderSettings,
)

settings: ProviderSettings = get_provider_settings("groq")

BASE_URL: Final[str] = settings.base_url
API_KEY: Final[str] = settings.api_key
MODEL: Final[str] = settings.model


client = OpenAI(base_url=BASE_URL, api_key=API_KEY)

SYSTEM_PROMPT: Final[str] = """
- You are a travel assistant
- you need answer travelers questions.
- Be polite and gentle
- Answer in a single sentence
"""

conversation = [
    {"role": "system", "content": SYSTEM_PROMPT},
]

questions = [
    "How far away is the Louvre from the Eiffel Tower (in miles) if you are driving?",
    "Where is the Arc de Triomphe?",
    "What are the must-see artworks at the Louvre Museum?",
]


def travel_chatbot():
    try:
        for question in questions:
            conversation.append({"role": "user", "content": question})
            response: ChatCompletion | None = client.chat.completions.create(
                messages=conversation,
                model=MODEL,
                temperature=0,
                max_completion_tokens=5000,
            )
            # print(response)
            if response:
                # print(response.choices[0])
                message = response.choices[0].message.content
                conversation.append({"role": "assistant", "content": message})

            else:
                print("No response")
    except OpenAIError as ex:
        print(ex)

    return conversation


def main():
    result = travel_chatbot()[1:]
    print(len(result))
    for data in result:
        print(f"{data.get("role")} - {data.get("content")}")


if __name__ == "__main__":
    main()
