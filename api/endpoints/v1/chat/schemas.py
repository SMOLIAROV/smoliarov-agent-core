from pydantic import BaseModel


class ChatIn(BaseModel):
    conversation_id: str
    message: str
