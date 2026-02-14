from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.tickets.infra.models import TicketCommentModel

class TicketCommentsRepository:
    async def add(self, db: AsyncSession, ticket_id: int, author_id: int, body: str, is_internal: bool):
        c = TicketCommentModel(
            ticket_id=ticket_id,
            author_id=author_id,
            body=body,
            is_internal=is_internal,
        )
        db.add(c)
        await db.commit()
        await db.refresh(c)
        return c

    async def list_for_ticket(self, db: AsyncSession, ticket_id: int, include_internal: bool):
        q = select(TicketCommentModel).where(TicketCommentModel.ticket_id == ticket_id).order_by(TicketCommentModel.id.asc())
        if not include_internal:
            q = q.where(TicketCommentModel.is_internal == False)  # noqa: E712
        res = await db.execute(q)
        return res.scalars().all()
