from django.shortcuts import get_object_or_404
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework.permissions import IsAuthenticated
from rest_framework import status
from .serializers import CustomTokenPairSerializer
from rest_framework_simplejwt.views import TokenObtainPairView
from rest_framework.response import Response
from rest_framework.views import APIView
from .models import User, Role
from companies.models import Companies
class RegisterView(APIView):
    def post(self, request):
        email = request.data.get('email')
        password = request.data.get('password')
        company_id = request.data.get('company_id')
        if not email or not password:
            return Response({"error": "Email and password are required."}, status=400)
        if User.objects.filter(email=email).exists():
            return Response({"error": "Email already exists."}, status=400)
        company = None
        company = get_object_or_404(Companies, id=company_id)        
        
        User.objects.create_user(email=email, password=password, company=company)
        
        return Response(
            {"message": "User registered successfully"},
            status=status.HTTP_201_CREATED
        )
class LoginView(TokenObtainPairView):
    serializer_class = CustomTokenPairSerializer


class LogoutView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        try:
            refresh_token = request.data["refresh"]
            token = RefreshToken(refresh_token)
            token.blacklist()

            return Response(
                {"message": "Logged out successfully"},
                status=status.HTTP_205_RESET_CONTENT
            )
        except Exception:
            return Response(
                {"error": "Invalid token"},
                status=status.HTTP_400_BAD_REQUEST
            )

ROLE_CREATION_RULES = {
    "SuperAdmin": ["Admin"],
    "Admin": ["Admin", "Manager", "Agent"],
    "Manager": ["Agent"]
}
     
class CreateUerView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self,request):
        creator = request.user
        creator_role = creator.role.name

        email = request.data.get("email")
        password = request.data.get("password")
        role_name = request.data.get("role")
        company_id = request.data.get("company_id")
        if not email or not password or not role_name:
            return Response(
                {"error": "email, password, role required"},
                status=400
            )
        allowed_roles = ROLE_CREATION_RULES.get(creator_role, [])

        if role_name not in allowed_roles:
            return Response(
                {"error": f"{creator_role} cannot create {role_name}"},
                status=403
            )
        company = None
        if creator_role == "SuperAdmin":
            if not company_id:
                return Response(
                    {"error": "company_id required"},
                    status=400
                )

            company = Companies.objects.get(id=company_id)      
        else:
            # Non superadmin uses their own company
            company = creator.company

        role = Role.objects.filter(
            name=role_name,
            company=company
        ).first()

        if not role:
            return Response(
                {"error": "Role not found"},
                status=404
            )

        user = User.objects.create_user(
            email=email,
            password=password,
            company=company,
            role=role
        )

        return Response(
            {
                "message": "User created successfully",
                "user": {
                    "email": user.email,
                    "role": user.role.name,
                    "company": user.company.name if user.company else None
                }
            },
            status=status.HTTP_201_CREATED
        )

# Create your views here.
