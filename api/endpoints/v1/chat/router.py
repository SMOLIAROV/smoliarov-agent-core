from fastapi import APIRouter
from fastapi.params import Depends

from api.core.responses.errors import (
    ChatSaveFailedError,
    LLMBadResponseError,
    LLMTimeoutError,
    LLMUnavailableError,
    SessionExpiredError,
    SessionNotFoundError,
    SessionRevokedError,
)
from api.core.responses.success.chat import SuccessResponseSent
from api.core.security.dependencies import get_current_session
from api.endpoints.v1.chat.schemas import ChatIn
from api.endpoints.v1.chat.services import ChatService
from api.openapi import documented_errors

router = APIRouter(prefix="/chat", dependencies=[Depends(get_current_session)])


@router.post(
    "",
    response_model=SuccessResponseSent,
    summary="Send a message to the agent",
    description="Runs the agent and saves the updated conversation history in Redis.",
    responses=documented_errors(
        LLMBadResponseError,
        SessionNotFoundError,
        SessionRevokedError,
        SessionExpiredError,
        ChatSaveFailedError,
        LLMUnavailableError,
        LLMTimeoutError,
    ),
)
async def chat(
    data: ChatIn,
) -> SuccessResponseSent:
    answer = await ChatService(data.conversation_id).chat(data.message)
    return SuccessResponseSent(message=answer)
