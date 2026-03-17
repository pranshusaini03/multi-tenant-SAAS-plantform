from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, BasePermission
from rest_framework import status

from companies.models import Companies
from accounts.services.rbac_service import seed_company_roles
from .serializers import CompanySerializer


class ManageCompanyPermission(BasePermission):

    def has_permission(self, request, view):

        user = request.user

        if not user or not user.role:
            return False

        return user.role.permissions.filter(
            code="MANAGE_COMPANY"
        ).exists()


class CompaniesView(APIView):

    permission_classes = [IsAuthenticated, ManageCompanyPermission]

    def get(self, request):

        companies = Companies.objects.all()
        serializer = CompanySerializer(companies, many=True)

        return Response(serializer.data)

    def post(self, request):

        serializer = CompanySerializer(data=request.data)

        if serializer.is_valid():
            company = serializer.save()

            seed_company_roles(company)

            return Response({
                "message": "Company created successfully",
                "company": serializer.data
            }, status=status.HTTP_201_CREATED)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


    def patch(self, request):

        company_id = request.query_params.get("id")

        try:
            company = Companies.objects.get(id=company_id)

        except Companies.DoesNotExist:
            return Response(
                {"error": "Company not found"},
                status=status.HTTP_404_NOT_FOUND
            )

        serializer = CompanySerializer(
            company,
            data=request.data,
            partial=True
        )

        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


    def delete(self, request):

        company_id = request.query_params.get("id")

        try:
            company = Companies.objects.get(id=company_id)
            company.delete()

            return Response(
                {"message": "Company deleted successfully"}
            )

        except Companies.DoesNotExist:
            return Response(
                {"error": "Company not found"},
                status=status.HTTP_404_NOT_FOUND
            )