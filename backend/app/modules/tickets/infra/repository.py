from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.tickets.infra.models import TicketModel
from app.modules.tickets.domain.ticket import Ticket
from app.modules.tickets.domain.status import TicketStatus


def _to_domain(m: TicketModel) -> Ticket:
    return Ticket(
        id=m.id,
        title=m.title,
        description=m.description,
        status=TicketStatus(m.status),
        created_by=m.created_by,
        assigned_to=m.assigned_to,
    )


class TicketRepository:
    async def create(self, db: AsyncSession, ticket: Ticket) -> Ticket:
        m = TicketModel(
            title=ticket.title,
            description=ticket.description,
            status=ticket.status.value,
            created_by=ticket.created_by,
            assigned_to=ticket.assigned_to,
        )
        db.add(m)
        await db.commit()
        await db.refresh(m)
        return _to_domain(m)

    async def get_by_id(self, db: AsyncSession, ticket_id: int) -> Ticket | None:
        res = await db.execute(select(TicketModel).where(TicketModel.id == ticket_id))
        m = res.scalar_one_or_none()
        return _to_domain(m) if m else None

    async def update(self, db: AsyncSession, ticket: Ticket) -> Ticket:
        res = await db.execute(select(TicketModel).where(TicketModel.id == ticket.id))
        m = res.scalar_one()
        m.title = ticket.title
        m.description = ticket.description
        m.status = ticket.status.value
        m.assigned_to = ticket.assigned_to
        await db.commit()
        await db.refresh(m)
        return _to_domain(m)

    async def list_for_user(self, db: AsyncSession, user_id: int, role: str) -> list[Ticket]:
        q = select(TicketModel).order_by(TicketModel.id.desc())

        # RBAC
        if role == "CLIENTE":
            q = q.where(TicketModel.created_by == user_id)
        elif role == "AGENTE":
            q = q.where(TicketModel.assigned_to == user_id)
        # ADMIN ve todo

        res = await db.execute(q)
        return [_to_domain(m) for m in res.scalars().all()]
