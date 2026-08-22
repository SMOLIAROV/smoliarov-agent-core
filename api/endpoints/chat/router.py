from fastapi import APIRouter

from api.endpoints.chat.schemas import ChatIn, ChatOut
from api.endpoints.chat.services import ChatService

router = APIRouter(prefix="/chat")

@router.post("")
async def chat(data: ChatIn):
    answer = await ChatService(data.conversation_id).chat(data.message)
    return ChatOut(message=answer)