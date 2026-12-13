from typing import Final

# from typing import Iterable
from openai import OpenAI, OpenAIError
from openai.types.chat.chat_completion import ChatCompletion

# from openai.types.chat import ChatCompletionMessageParam
from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    PositiveInt,
    model_validator,
    ValidationError,
)
from datacamp_ai_engineering.provider_config import (
    get_provider_settings,
    ProviderSettings,
)

settings: ProviderSettings = get_provider_settings("groq")

BASE_URL: Final[str] = settings.base_url
API_KEY: Final[str] = settings.api_key
MODEL: Final[str] = settings.model
SYSTEM_PROMPT: Final[str] = """
- You are a text analysis assistant
- You will be given a text excerpt.
- The input text maybe one line or more than one line.
- You need to infer the language and the number of sentences of the given delimited text
- then if the text contains more than one sentence, generate a suitable title for it.
- Input text will be given to in a triple backticks quote like like this - ```sample text```
"""

client = OpenAI(base_url=BASE_URL, api_key=API_KEY)


class TextAnalysisLLM(BaseModel):
    language: str = Field(
        ...,
        description="the detected language like English, French, German etc.",
    )
    sentence_count: PositiveInt = Field(
        ..., description="the number of sentences as an integer"
    )
    title: str | None = Field(
        ...,
        description="""
            a suitable title if there is more than one sentence,
            or None if there is only one sentence (replacing "N/A")
        """,
    )

    model_config = ConfigDict(strict=True)

    @model_validator(mode="after")
    def validate_title(self):
        if self.sentence_count == 1 and self.title is not None:
            raise ValueError("Title should be None for single sentence")
        return self


class TextAnalysis(TextAnalysisLLM):
    text: str = Field(..., description="the original input excerpt")


def analyze_text(text: str) -> TextAnalysis | None:
    try:
        message_list = [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": f"```{text}```"},
        ]
        response: ChatCompletion | None = client.chat.completions.parse(
            messages=message_list,
            model=MODEL,
            response_format=TextAnalysisLLM,
        )
        if response:
            parsed = response.choices[0].message.parsed
            result = TextAnalysis(text=text, **parsed.model_dump())
            return result
    except OpenAIError as ex:
        print(ex)


def main():
    text = """
Docker packages an application with all its dependencies into a single container.
This ensures the code runs identically on a developer's laptop and in production.
Teams adopt it to eliminate environment mismatches.
"""
    result = analyze_text(text)
    print(result.model_dump_json(indent=4))


if __name__ == "__main__":
    main()
