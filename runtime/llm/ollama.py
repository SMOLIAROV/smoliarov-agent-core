from collections.abc import Iterator

from ollama import Client

from runtime.config import OLLAMA_HOST
from runtime.llm.client import LLMClient


class OllamaClient(LLMClient):
    def __init__(self, model: str):
        self.client = Client(host=OLLAMA_HOST)
        self.model = model

    def chat(
        self,
        messages: list[dict[str, str]],
    ) -> Iterator[str]:
        stream = self.client.chat(
            model=self.model,
            messages=messages,
            stream=True,
            think=False,
            options={
                "num_predict": 128,
                "temperature": 0.2,
            },
        )

        for chunk in stream:
            content = chunk.message.content

            if content:
                yield content
