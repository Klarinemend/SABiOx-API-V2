""" Schemas for chat request and response models."""
from pydantic import BaseModel
from typing import Optional

class ChatRequest(BaseModel):
    message: Optional[str] = None
    confirm: bool = False

    
class ChatResponse(BaseModel): 
    current_step: str 
    assistant_message: str 
    can_advance: bool