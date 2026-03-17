from urllib import request

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated,BasePermission
from rest_framework import status

from companies.models import Companies
from .models import SLA
from .serializers import SLASerializer
from .services.sla_service import (create_update_sla, 
                                   get_sla_by_priority,
                                   list_sla)


class configureSLAPermission(BasePermission):
    def has_permission(self, request, view):

        user = request.user

        if not user or not user.role:
            return False
        
        return user.role.permissions.filter(code='CONFIGURE_SLA').exists()
        
class SLAView(APIView):

    permission_classes = [IsAuthenticated,configureSLAPermission]

    def get(self,request):
        if request.user.role.name == 'SuperAdmin':
             slas = SLA.objects.all()
             return Response(SLASerializer(slas, many=True).data)
        
        company = request.user.company
        slas=list_sla(company)
        serializer = SLASerializer(slas, many=True)
        return Response(serializer.data)
    
    def post(self, request):
        try:
            if request.user.role.name == 'SuperAdmin':
                company_id = request.query_params.get('company_id')

                if not company_id:
                    return Response({
                        "error": "company_id is required for SuperAdmin"
                    }, status=status.HTTP_400_BAD_REQUEST)

                company = Companies.objects.get(id=company_id)
            else:
                if not request.user.company:
                    return Response({
                        "error": "User is not associated with any company"
                    }, status=status.HTTP_400_BAD_REQUEST)

                company = request.user.company

        except Companies.DoesNotExist:
            return Response({
                "error": "Company not found"
            }, status=status.HTTP_404_NOT_FOUND)

        sla = create_update_sla(company, request.data)
        serializer = SLASerializer(sla)

        return Response({
            "message": "SLA created/updated successfully",
            "data": serializer.data
        }, status=status.HTTP_201_CREATED)
    
    def patch(self,request):

        try:
            if request.user.role.name == 'SuperAdmin':
                company_id = request.query_params.get('company_id')

                if not company_id:
                    return Response({
                        "error": "company_id is required for SuperAdmin"
                    }, status=status.HTTP_400_BAD_REQUEST)

                company = Companies.objects.get(id=company_id)
            else:
                if not request.user.company:
                    return Response({
                        "error": "User is not associated with any company"
                    }, status=status.HTTP_400_BAD_REQUEST)

                company = request.user.company

        except Companies.DoesNotExist:
            return Response({
                "error": "Company not found"
            }, status=status.HTTP_404_NOT_FOUND)
        
        priority = request.data.get('priority')
        try:
            sla= SLA.objects.get(company=company,priority=priority)
        except SLA.DoesNotExist:
            return Response({
                "error": "SLA not found"
            },status = status.HTTP_404_NOT_FOUND)
        
        serializer = SLASerializer(sla, 
                                   data=request.data, partial=True)
        
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
