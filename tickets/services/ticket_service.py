from tickets.models import Ticket, TicketEvent
from django.utils import timezone
from datetime import timedelta

from slas.services.sla_service import get_sla_by_priority


def create_ticket(user, company, data):

    priority = data.get("priority")

    sla = get_sla_by_priority(company, priority)

    now = timezone.now()

    response_due = None
    resolution_due = None

    if sla:
        response_due = now + timedelta(minutes=sla.response_time)
        resolution_due = now + timedelta(minutes=sla.resolution_time)

    ticket = Ticket.objects.create(
        company=company,
        created_by=user,
        branch=data.get("branch"),
        priority=priority,
        response_due_at=response_due,
        resolution_due_at=resolution_due
    )

    TicketEvent.objects.create(
        ticket=ticket,
        user=user,
        event_type="CREATED",
        description="Ticket created"
    )

    return ticket


def list_tickets(company):
    return Ticket.objects.filter(
        company=company
    ).select_related(
        "created_by",
        "assigned_agent"
    )


def get_ticket(ticket_id, company):
    return Ticket.objects.filter(
        id=ticket_id,
        company=company
    ).first()


def update_ticket_status(ticket, status_value, user):

    ticket.status = status_value

    # ✅ First response logic
    if status_value == "IN_PROGRESS" and not ticket.first_responded_at:
        ticket.first_responded_at = timezone.now()

        if ticket.response_due_at and ticket.first_responded_at > ticket.response_due_at:
            ticket.is_response_breached = True

    # ✅ Resolve logic
    if status_value == "RESOLVED":
        ticket.resolved_at = timezone.now()

        if ticket.resolution_due_at and ticket.resolved_at > ticket.resolution_due_at:
            ticket.is_resolution_breached = True

    ticket.save()

    TicketEvent.objects.create(
        ticket=ticket,
        user=user,
        event_type="STATUS_CHANGED",
        description=f"Status changed to {status_value}"
    )

    return ticket


def delete_ticket(ticket):
    ticket.delete()