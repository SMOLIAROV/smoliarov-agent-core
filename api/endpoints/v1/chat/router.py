from fastapi import APIRouter
from fastapi.params import Depends

from api.core.security.dependencies import get_current_session
from api.endpoints.v1.chat.schemas import ChatIn, ChatOut
from api.endpoints.v1.chat.services import ChatService

router = APIRouter(
    prefix="/chat",
    tags=["chat"],
    dependencies=[Depends(get_current_session)]
)


@router.post("", response_model=ChatOut)
async def chat(
    data: ChatIn,
):
    answer = await ChatService(data.conversation_id).chat(data.message)
    return ChatOut(message=answer)