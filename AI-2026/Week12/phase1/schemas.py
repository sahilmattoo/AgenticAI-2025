"""Pydantic contracts shared by the UI and conversation service."""

from enum import Enum

from pydantic import BaseModel, ConfigDict, Field


class Persona(str, Enum):
    TECH = "Tech"
    BUSINESS_LEADER = "Business Leaders"
    HR = "HR"
    MANAGER = "Managers"


class ChatRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    session_id: str = Field(min_length=1)
    message: str = Field(min_length=1, max_length=20_000)
    persona: Persona
    model_name: str = Field(min_length=1)


class ChatResponse(BaseModel):
    session_id: str
    content: str = Field(min_length=1)
    persona: Persona
    model_name: str


class SessionInfo(BaseModel):
    session_id: str
    title: str
    persona: Persona

