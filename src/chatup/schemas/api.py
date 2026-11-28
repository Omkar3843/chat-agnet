from pydantic import BaseModel, Field
from typing import Literal

class LoginRequest(BaseModel):
    user_id: str = Field(..., description="The user ID")
    display_name: str = Field(..., description="The display name of the user")


class UserResponse(BaseModel):
    user_id: str = Field(..., description="The user ID")
    display_name: str = Field(..., description="The display name of the user")

class ThreadCreate(BaseModel):
    title: str = Field("New Thread", description="The title of the thread")

class ThreadUpdate(BaseModel):
    title: str = Field(..., description="The title of the thread")

class ThreadResponse(BaseModel):
    thread_id: str = Field(..., description="The thread ID")
    title: str = Field(..., description="The title of the thread")
    created_at: str | None = Field(None, description="The timestamp of the thread creation")
    updated_at: str | None = Field(None, description="The timestamp of the thread last update")

class messageItem(BaseModel):
    role: Literal["user", "assistant"] = Field(..., description="The role of the message")
    content: str = Field(..., description="The content of the message")

class MessageListResponse(BaseModel):
    messages: list[messageItem] = Field(..., description="The list of messages")
    thread_id: str = Field(..., description="The thread ID")


class ChatRequest(BaseModel):
    message: str = Field(..., description="The message to send to the assistant")

class ChatResponse(BaseModel):
    reply: str = Field(..., description="The reply from the assistant")
    thread_id: str = Field(..., description="The thread ID")


class MemoryListResponse(BaseModel):
    profile: list[dict] = Field(..., description="The profile of the user")
    semantic: list[dict] = Field(..., description="The semantic memories")
    episodic: list[dict] = Field(..., description="The episodic memories")
    procedural: list[dict] = Field(..., description="The procedural memories")
