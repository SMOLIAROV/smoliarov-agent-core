from fastapi import APIRouter
from fastapi.params import Depends

from api.core.responses.success.chat import SuccessResponseSent
from api.core.security.dependencies import get_current_session
from api.endpoints.v1.chat.schemas import ChatIn
from api.endpoints.v1.chat.services import ChatService

router = APIRouter(
    prefix="/chat", tags=["chat"], dependencies=[Depends(get_current_session)]
)


@router.post("", response_model=SuccessResponseSent)
async def chat(
    data: ChatIn,
) -> SuccessResponseSent:
    answer = await ChatService(data.conversation_id).chat(data.message)
    return SuccessResponseSent(message=answer)
