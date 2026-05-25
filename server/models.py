from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime

class UserLoginRequest(BaseModel):
    username: str

class UserResponse(BaseModel):
    id: int
    username: str
    created_at: Optional[str] = None

class ConversationCreate(BaseModel):
    title: Optional[str] = ""

class ConversationUpdate(BaseModel):
    title: str

class ConversationResponse(BaseModel):
    id: int
    user_id: int
    title: str
    created_at: Optional[str] = None
    updated_at: Optional[str] = None

class MessageResponse(BaseModel):
    id: int
    conversation_id: int
    role: str
    content: str
    created_at: Optional[str] = None

class ChatRequest(BaseModel):
    message: str

class ProjectResponse(BaseModel):
    id: int
    conversation_id: int
    message_id: int
    html_content: str
    status: str
    created_at: Optional[str] = None

class ProjectUpdate(BaseModel):
    html_content: str
