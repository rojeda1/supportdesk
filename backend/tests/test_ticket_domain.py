import pytest
from app.modules.tickets.domain.ticket import Ticket
from app.modules.tickets.domain.status import TicketStatus
from app.core.errors import AppError

def test_valid_transition_open_to_in_progress():
    t = Ticket(None, "t", "d", TicketStatus.OPEN, 1, None)
    t2 = t.change_status(TicketStatus.IN_PROGRESS)
    assert t2.status == TicketStatus.IN_PROGRESS

def test_invalid_transition_closed_to_open():
    t = Ticket(None, "t", "d", TicketStatus.CLOSED, 1, None)
    with pytest.raises(AppError):
        t.change_status(TicketStatus.OPEN)
