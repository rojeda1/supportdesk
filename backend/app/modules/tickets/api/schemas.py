from pydantic import BaseModel, Field
from typing import Literal

TicketStatusLiteral = Literal["OPEN", "IN_PROGRESS", "CLOSED"]

class TicketCreateRequest(BaseModel):
    title: str = Field(min_length=3, max_length=200)
    description: str = Field(min_length=5, max_length=5000)

class TicketResponse(BaseModel):
    id: int
    title: str
    description: str
    status: TicketStatusLiteral
    created_by: int
    assigned_to: int | None

class AssignRequest(BaseModel):
    agent_id: int

class ChangeStatusRequest(BaseModel):
    status: TicketStatusLiteral

class CommentCreateRequest(BaseModel):
    body: str = Field(min_length=1, max_length=5000)
    is_internal: bool = False

class CommentResponse(BaseModel):
    id: int
    ticket_id: int
    author_id: int
    body: str
    is_internal: bool

