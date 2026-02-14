from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.shared.db.session import get_db
from app.modules.auth.api.deps import get_current_user
from app.modules.tickets.application.service import TicketService
from app.modules.tickets.api.schemas import TicketCreateRequest, TicketResponse, AssignRequest, ChangeStatusRequest
from app.modules.tickets.domain.status import TicketStatus
from app.modules.tickets.api.schemas import CommentCreateRequest, CommentResponse


router = APIRouter()
service = TicketService()

def _to_response(t) -> TicketResponse:
    return TicketResponse(
        id=t.id,
        title=t.title,
        description=t.description,
        status=t.status.value,
        created_by=t.created_by,
        assigned_to=t.assigned_to,
    )

@router.post("/", response_model=TicketResponse)
async def create_ticket(payload: TicketCreateRequest, db: AsyncSession = Depends(get_db), user=Depends(get_current_user)):
    t = await service.create_ticket(db, payload.title, payload.description, created_by=user.id)
    return _to_response(t)

@router.get("/", response_model=list[TicketResponse])
async def list_tickets(db: AsyncSession = Depends(get_db), user=Depends(get_current_user)):
    tickets = await service.list_tickets(db, actor_id=user.id, actor_role=user.role)
    return [_to_response(t) for t in tickets]

@router.get("/{ticket_id}", response_model=TicketResponse)
async def get_ticket(ticket_id: int, db: AsyncSession = Depends(get_db), user=Depends(get_current_user)):
    t = await service.get_ticket(db, ticket_id, actor_id=user.id, actor_role=user.role)
    return _to_response(t)

@router.post("/{ticket_id}/assign", response_model=TicketResponse)
async def assign_ticket(ticket_id: int, payload: AssignRequest, db: AsyncSession = Depends(get_db), user=Depends(get_current_user)):
    t = await service.assign_ticket(db, ticket_id, agent_id=payload.agent_id, actor_id=user.id, actor_role=user.role)
    return _to_response(t)

@router.post("/{ticket_id}/status", response_model=TicketResponse)
async def change_status(ticket_id: int, payload: ChangeStatusRequest, db: AsyncSession = Depends(get_db), user=Depends(get_current_user)):
    t = await service.change_status(db, ticket_id, TicketStatus(payload.status), actor_id=user.id, actor_role=user.role)
    return _to_response(t)

@router.post("/{ticket_id}/comments", response_model=CommentResponse)
async def add_comment(ticket_id: int, payload: CommentCreateRequest, db: AsyncSession = Depends(get_db), user=Depends(get_current_user)):
    c = await service.add_comment(db, ticket_id, user.id, user.role, payload.body, payload.is_internal)
    return CommentResponse(
        id=c.id,
        ticket_id=c.ticket_id,
        author_id=c.author_id,
        body=c.body,
        is_internal=c.is_internal,
    )

@router.get("/{ticket_id}/comments", response_model=list[CommentResponse])
async def list_comments(ticket_id: int, db: AsyncSession = Depends(get_db), user=Depends(get_current_user)):
    comments = await service.list_comments(db, ticket_id, user.id, user.role)
    return [
        CommentResponse(
            id=c.id,
            ticket_id=c.ticket_id,
            author_id=c.author_id,
            body=c.body,
            is_internal=c.is_internal,
        )
        for c in comments
    ]

