from django.db import models
from companies.models import Companies


class SLA(models.Model):

    PRIORITY_CHOICES = [
        ("LOW", "Low"),
        ("MEDIUM", "Medium"),
        ("HIGH", "High"),
        ("CRITICAL", "Critical"),
    ]

    company = models.ForeignKey(
        Companies,
        on_delete=models.CASCADE,
        related_name="slas"
    )

    priority = models.CharField(
        max_length=20,
        choices=PRIORITY_CHOICES
    )

    response_time = models.IntegerField(
        help_text="Time in minutes to first response"
    )

    resolution_time = models.IntegerField(
        help_text="Time in minutes to resolve"
    )

    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ("company", "priority")

    def __str__(self):
        return f"{self.company.name} - {self.priority}"