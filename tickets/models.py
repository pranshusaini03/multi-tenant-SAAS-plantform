from django.db import models

from companies.models import Companies
from accounts.models import User

class Ticket(models.Model):

    PRIORITY_CHOICES = [
        ("LOW", "Low"),
        ("MEDIUM", "Medium"),
        ("HIGH", "High"),
        ("CRITICAL", "Critical"),
    ]

    STATUS_CHOICES = [
        ("OPEN", "Open"),
        ("IN_PROGRESS", "In Progress"),
        ("RESOLVED", "Resolved"),
        ("CLOSED", "Closed"),
    ]

    company = models.ForeignKey(Companies, 
                                on_delete=models.CASCADE,
                                related_name="tickets")
    
    created_by = models.ForeignKey(User, 
                                   on_delete=models.CASCADE,
                                   related_name="created_tickets")
    
    assigned_agent = models.ForeignKey(User,
                                       on_delete=models.SET_NULL,
                                        null=True,
                                        blank=True,
                                        related_name="assigned_tickets")
    
    branch = models.CharField(max_length=100,
                              null=True,
                            blank=True)
    priority = models.CharField(
        max_length=20,
        choices=PRIORITY_CHOICES
    )
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="OPEN"
    )
    first_responded_at = models.DateTimeField(null=True, blank=True)
    resolved_at = models.DateTimeField(null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    response_due_at = models.DateTimeField(null=True, blank=True)
    resolution_due_at = models.DateTimeField(null=True, blank=True)

    is_response_breached = models.BooleanField(default=False)
    is_resolution_breached = models.BooleanField(default=False)
    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"Ticket-{self.id} ({self.status})"


class TicketEvent(models.Model):
    EVENT_TYPES = [
        ("CREATED", "Created"),
        ("ASSIGNED", "Assigned"),
        ("STATUS_CHANGED", "Status Changed"),
        ("COMMENT", "Comment"),
        ("RESOLVED", "Resolved"),
    ]

    ticket = models.ForeignKey(
        Ticket,
        on_delete=models.CASCADE,
        related_name="events"
    )

    user = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True
    )

    event_type = models.CharField(
        max_length=50,
        choices=EVENT_TYPES
    )

    description = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["created_at"]

    def __str__(self):
        return f"{self.ticket.id} - {self.event_type}"
# Create your models here.
