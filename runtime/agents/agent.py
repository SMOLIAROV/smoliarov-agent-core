from collections.abc import Iterator

from runtime.llm.client import LLMClient
from runtime.prompts.builder import build_system_prompt


class Agent:
    def __init__(self, llm: LLMClient) -> None:
        self.llm = llm
        self.messages = [
            {
                "role": "system",
                "content": build_system_prompt(),
            }
        ]

    def run(self, message: str) -> Iterator[str]:
        self.messages.append({
            "role": "user",
            "content": message,
        })

        chunks = list(self.llm.chat(self.messages))
        answer = "".join(chunks)

        self.messages.append({
            "role": "assistant",
            "content": answer,
        })

        yield answer