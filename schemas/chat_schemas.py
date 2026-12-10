from pydantic import BaseModel

class ChatSchemas(BaseModel):
    message: str