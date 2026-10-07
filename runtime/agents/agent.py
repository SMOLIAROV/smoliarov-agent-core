from runtime.llm.client import LLMClient
from runtime.prompts.builder import build_system_prompt


class Agent:
    def __init__(self, llm: LLMClient) -> None:
        self.llm = llm

    def run(
        self, messages: list[dict[str, str]], message: str
    ) -> tuple[str, list[dict[str, str]]]:
        if not messages:
            messages = [
                {
                    "role": "system",
                    "content": build_system_prompt(),
                }
            ]

        messages.append(
            {
                "role": "user",
                "content": message,
            }
        )

        chunks = self.llm.chat(messages)
        answer = "".join(chunks)

        messages.append(
            {
                "role": "assistant",
                "content": answer,
            }
        )

        return answer, messages
