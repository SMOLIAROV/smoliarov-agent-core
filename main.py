import asyncio

from runtime.agents.agent import Agent
from runtime.chat.console import ConsoleChat
from runtime.config import MODEL
from runtime.llm.ollama import OllamaClient


async def main() -> None:
    llm = OllamaClient(MODEL)
    agent = Agent(llm)
    chat = ConsoleChat(agent)

    chat.run()

if __name__ == "__main__":
    asyncio.run(main())