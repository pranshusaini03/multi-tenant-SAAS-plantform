from rest_framework import serializers
from .models import Ticket, TicketEvent


class TicketSerializer(serializers.ModelSerializer):

    class Meta:
        model = Ticket
        fields = "__all__"
        read_only_fields = [
            "id",
            "company",
            "created_by",
            "created_at",
            "updated_at",
            "first_responded_at",
            "resolved_at",
            "is_response_breached",
            "is_resolution_breached"
        ]


class TicketEventSerializer(serializers.ModelSerializer):

    class Meta:
        model = TicketEvent
        fields = "__all__"