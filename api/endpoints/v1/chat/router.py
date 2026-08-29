from fastapi import APIRouter

from api.endpoints.v1.chat.schemas import ChatIn, ChatOut
from api.endpoints.v1.chat.services import ChatService


router = APIRouter(prefix="/chat")


@router.post("", response_model=ChatOut)
async def chat(data: ChatIn):
    answer = await ChatService(data.conversation_id).chat(data.message)
    return ChatOut(message=answer)