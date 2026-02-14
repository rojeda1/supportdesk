from dataclasses import dataclass
from app.core.errors import AppError
from .status import TicketStatus, ALLOWED_TRANSITIONS

@dataclass(frozen=True)
class Ticket:
    id: int | None
    title: str
    description: str
    status: TicketStatus
    created_by: int
    assigned_to: int | None

    def change_status(self, new_status: TicketStatus) -> "Ticket":
        if new_status == self.status:
            return self
        if new_status not in ALLOWED_TRANSITIONS[self.status]:
            raise AppError(
                f"Transición inválida: {self.status} -> {new_status}",
                status_code=400,
                code="invalid_status_transition",
            )
        return Ticket(
            id=self.id,
            title=self.title,
            description=self.description,
            status=new_status,
            created_by=self.created_by,
            assigned_to=self.assigned_to,
        )

    def assign(self, agent_id: int) -> "Ticket":
        if self.status == TicketStatus.CLOSED:
            raise AppError("No se puede asignar un ticket cerrado", 400, "ticket_closed")
        return Ticket(
            id=self.id,
            title=self.title,
            description=self.description,
            status=self.status,
            created_by=self.created_by,
            assigned_to=agent_id,
        )
