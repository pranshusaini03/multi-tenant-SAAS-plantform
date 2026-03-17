from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, BasePermission
from rest_framework import status

from .serializers import TicketSerializer
from tickets.services.ticket_service import (
    create_ticket,
    list_tickets,
    get_ticket,
    update_ticket_status,
    delete_ticket
)
from tickets.models import Ticket


class ManageCompanyPermission(BasePermission):

    method_permission_map = {
        "GET": ["VIEW_ALL_TICKETS", "VIEW_OWN_TICKETS"],
        "POST": ["CREATE_TICKET"],
        "PATCH": ["CHANGE_STATUS", "UPDATE_TICKET"],
        "DELETE": ["UPDATE_TICKET"],
    }

    def has_permission(self, request, view):

        user = request.user

        if not user or not user.is_authenticated:
            return False

        # SuperAdmin bypass
        if user.role.name == "SuperAdmin":
            return True

        required_permissions = self.method_permission_map.get(request.method, [])

        if not required_permissions:
            return True

        user_permissions = user.role.permissions.values_list("code", flat=True)

        return any(p in user_permissions for p in required_permissions)


class TicketView(APIView):

    permission_classes = [IsAuthenticated, ManageCompanyPermission]

    def get(self, request):

        if not request.user.company:
            return Response(
                {"error": "User is not assigned to any company"},
                status=status.HTTP_400_BAD_REQUEST
            )

        tickets = list_tickets(request.user.company)
        serializer = TicketSerializer(tickets, many=True)

        return Response(serializer.data)

    def post(self, request):

        if not request.user.company:
            return Response(
                {"error": "User is not assigned to any company"},
                status=status.HTTP_400_BAD_REQUEST
            )

        priority = request.data.get("priority")

        if not priority:
            return Response(
                {"error": "priority is required"},
                status=status.HTTP_400_BAD_REQUEST
            )

        if priority not in dict(Ticket.PRIORITY_CHOICES):
            return Response(
                {"error": "Invalid priority"},
                status=status.HTTP_400_BAD_REQUEST
            )

        ticket = create_ticket(
            user=request.user,
            company=request.user.company,
            data=request.data
        )

        serializer = TicketSerializer(ticket)

        return Response(serializer.data, status=status.HTTP_201_CREATED)

    def patch(self, request):

        ticket_id = request.query_params.get("id")

        if not ticket_id:
            return Response(
                {"error": "id is required"},
                status=status.HTTP_400_BAD_REQUEST
            )

        ticket = get_ticket(ticket_id, request.user.company)

        if not ticket:
            return Response(
                {"error": "Ticket not found"},
                status=status.HTTP_404_NOT_FOUND
            )

        status_value = request.data.get("status")

        if not status_value:
            return Response(
                {"error": "status is required"},
                status=status.HTTP_400_BAD_REQUEST
            )

        if status_value not in dict(Ticket.STATUS_CHOICES):
            return Response(
                {"error": "Invalid status"},
                status=status.HTTP_400_BAD_REQUEST
            )

        ticket = update_ticket_status(
            ticket,
            status_value,
            request.user
        )

        serializer = TicketSerializer(ticket)

        return Response(serializer.data)

    def delete(self, request):

        ticket_id = request.query_params.get("id")

        if not ticket_id:
            return Response(
                {"error": "id is required"},
                status=status.HTTP_400_BAD_REQUEST
            )

        ticket = get_ticket(ticket_id, request.user.company)

        if not ticket:
            return Response(
                {"error": "Ticket not found"},
                status=status.HTTP_404_NOT_FOUND
            )

        delete_ticket(ticket)

        return Response({"message": "Ticket deleted"})