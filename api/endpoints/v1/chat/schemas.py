from pydantic import BaseModel


class ChatIn(BaseModel):
    conversation_id: str
    message: str


class ChatOut(BaseModel):
    message: str
