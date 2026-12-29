from pydantic import BaseModel , ConfigDict

class ChatRecordCreate(BaseModel):
    user_prompt:str
    ai_response:str
    model_used:str
    tokens_used:int

class ChatRecordResponse(BaseModel):
    id:int
    user_prompt:str
    ai_response:str
    model_used:str
    tokens_used:int

    model_config = ConfigDict(from_attributes=True)

