from api.core.responses.errors import AppError, ChatSaveFailedError
from api.core.responses.errors.infrastructure import LLMUnavailableError
from api.endpoints.v1.chat.repositories import ChatRepository
from runtime.agents.agent import Agent
from runtime.config import MODEL
from runtime.llm.ollama import OllamaClient


class ChatService:
    def __init__(self, conversation_id: str):
        self.conversation_id = conversation_id
        self.repo = ChatRepository(conversation_id)
        self.llm = OllamaClient(MODEL)
        self.agent = Agent(self.llm)

    async def chat(self, message: str) -> str:

        messages = await self.repo.get_history()

        try:
            answer, messages = self.agent.run(messages, message)
        except AppError:
            raise
        except Exception as e:
            raise LLMUnavailableError() from e

        try:
            await self.repo.save_history(messages)
        except AppError:
            raise
        except Exception as e:
            raise ChatSaveFailedError() from e

        return answer
