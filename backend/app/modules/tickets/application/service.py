from app.core.errors import AppError
from app.modules.tickets.domain.ticket import Ticket
from app.modules.tickets.domain.status import TicketStatus
from app.modules.tickets.infra.repository import TicketRepository
from app.modules.tickets.infra.comments_repository import TicketCommentsRepository
from app.shared.audit.repository import AuditRepository
from app.shared.mail.factory import get_email_sender
from app.shared.mail.templates import ticket_created_html, ticket_status_changed_html
from app.modules.auth.infra.user_repository import UserRepository
from app.shared.queue import get_queue
from app.shared.mail.jobs import send_email_job
from rq import Retry

from sqlalchemy.ext.asyncio import AsyncSession


class TicketService:
    def __init__(self) -> None:
        self.repo = TicketRepository()
        self.comments_repo = TicketCommentsRepository()
        self.audit = AuditRepository()
        self.mailer = get_email_sender()
        self.user_repo = UserRepository()
        self.queue = get_queue();

    async def create_ticket(self, db: AsyncSession, title: str, description: str, created_by: int) -> Ticket:
        t = Ticket(
            id=None,
            title=title,
            description=description,
            status=TicketStatus.OPEN,
            created_by=created_by,
            assigned_to=None,
        )
        created = await self.repo.create(db, t)
        await self.audit.log(
            db,
            actor_id=created_by,
            action="ticket_created",
            entity="ticket",
            entity_id=created.id,
            meta={"title": created.title},
        )

        creator = await self.user_repo.get_by_id(db, created_by)
        to_email = creator.email if creator else ""
        if to_email:
            try:
                html = ticket_created_html(created.id, created.title, created.description, to_email)
                # self.mailer.send(to=to_email, subject=f"Ticket creado #{created.id}", html=html)
                idem_key = f"ticket:{created.id}:created"
                self.queue.enqueue(
                    send_email_job, 
                    to_email, 
                    f"Ticket creado #{created.id}", 
                    html,
                    idem_key=idem_key,
                    retry=Retry(max=5, interval=[10, 30, 60, 120, 300]),
                    job_timeout=30,
                )
            except Exception:
                pass

        return created


    async def assign_ticket(self, db: AsyncSession, ticket_id: int, agent_id: int, actor_id: int, actor_role: str) -> Ticket:
        if actor_role != "ADMIN":
            raise AppError("Solo ADMIN puede asignar tickets", 403, "forbidden")

        t = await self.repo.get_by_id(db, ticket_id)
        if not t:
            raise AppError("Ticket no encontrado", 404, "ticket_not_found")

        t2 = t.assign(agent_id)
        updated = await self.repo.update(db, t2)
        await self.audit.log(
            db,
            actor_id=actor_id,  # o user admin? mejor actor real:
            action="ticket_assigned",
            entity="ticket",
            entity_id=updated.id,
            meta={"assigned_to": agent_id},
        )
        return updated

    async def change_status(self, db: AsyncSession, ticket_id: int, new_status: TicketStatus, actor_id: int, actor_role: str) -> Ticket:
        t = await self.repo.get_by_id(db, ticket_id)
        if not t:
            raise AppError("Ticket no encontrado", 404, "ticket_not_found")

        # Permisos:
        # - CLIENTE solo puede cerrar su propio ticket (opcional)
        # - AGENTE solo sus asignados
        # - ADMIN cualquiera
        if actor_role == "CLIENTE":
            if t.created_by != actor_id:
                raise AppError("No autorizado", 403, "forbidden")
            if new_status != TicketStatus.CLOSED:
                raise AppError("Cliente solo puede cerrar el ticket", 403, "forbidden")
        elif actor_role == "AGENTE":
            if t.assigned_to != actor_id:
                raise AppError("No autorizado", 403, "forbidden")
        # ADMIN ok

        t2 = t.change_status(new_status)
        updated = await self.repo.update(db, t2)
        await self.audit.log(
            db,
            actor_id=actor_id,
            action="ticket_status_changed",
            entity="ticket",
            entity_id=updated.id,
            meta={"from": t.status.value, "to": updated.status.value},
        )
        
        creator = await self.user_repo.get_by_id(db, t.created_by)
        if creator:
            try:
                html = ticket_status_changed_html(updated.id, t.status.value, updated.status.value)
                # self.mailer.send(to=creator.email, subject=f"Ticket #{updated.id}: estado {updated.status.value}", html=html)
                idem_key = f"ticket:{updated.id}:status:{updated.status.value}"
                self.queue.enqueue(
                    send_email_job, 
                    creator.email, 
                    f"Ticket #{updated.id}: estado {updated.status.value}", 
                    html,
                    idem_key=idem_key,
                    retry=Retry(max=5, interval=[10, 30, 60, 120, 300]),  # backoff manual 
                    job_timeout=30
                )
            except Exception:
                pass

        return updated

    async def list_tickets(self, db: AsyncSession, actor_id: int, actor_role: str) -> list[Ticket]:
        return await self.repo.list_for_user(db, actor_id, actor_role)

    async def get_ticket(self, db: AsyncSession, ticket_id: int, actor_id: int, actor_role: str) -> Ticket:
        t = await self.repo.get_by_id(db, ticket_id)
        if not t:
            raise AppError("Ticket no encontrado", 404, "ticket_not_found")

        # RBAC detalle
        if actor_role == "CLIENTE" and t.created_by != actor_id:
            raise AppError("No autorizado", 403, "forbidden")
        if actor_role == "AGENTE" and t.assigned_to != actor_id:
            raise AppError("No autorizado", 403, "forbidden")

        return t
    
    async def add_comment(self, db: AsyncSession, ticket_id: int, actor_id: int, actor_role: str, body: str, is_internal: bool):
        t = await self.repo.get_by_id(db, ticket_id)
        if not t:
            raise AppError("Ticket no encontrado", 404, "ticket_not_found")

        # permisos para comentar:
        if actor_role == "CLIENTE" and t.created_by != actor_id:
            raise AppError("No autorizado", 403, "forbidden")
        if actor_role == "AGENTE" and t.assigned_to != actor_id:
            raise AppError("No autorizado", 403, "forbidden")

        # cliente NO puede comentar interno
        if actor_role == "CLIENTE" and is_internal:
            raise AppError("Cliente no puede crear comentarios internos", 403, "forbidden")

        c = await self.comments_repo.add(db, ticket_id, actor_id, body, is_internal)
        await self.audit.log(
            db,
            actor_id=actor_id,
            action="ticket_comment_added",
            entity="ticket",
            entity_id=ticket_id,
            meta={"comment_id": c.id, "is_internal": is_internal},
        )
        return c


    async def list_comments(self, db: AsyncSession, ticket_id: int, actor_id: int, actor_role: str):
        t = await self.repo.get_by_id(db, ticket_id)
        if not t:
            raise AppError("Ticket no encontrado", 404, "ticket_not_found")

        if actor_role == "CLIENTE" and t.created_by != actor_id:
            raise AppError("No autorizado", 403, "forbidden")
        if actor_role == "AGENTE" and t.assigned_to != actor_id:
            raise AppError("No autorizado", 403, "forbidden")

        include_internal = actor_role in ("ADMIN", "AGENTE")
        return await self.comments_repo.list_for_ticket(db, ticket_id, include_internal)

