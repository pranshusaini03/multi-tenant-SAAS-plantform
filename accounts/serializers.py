from rest_framework_simplejwt.serializers import TokenObtainPairSerializer


class CustomTokenPairSerializer(TokenObtainPairSerializer):

    @classmethod
    def get_token(cls, user):
        token = super().get_token(user)

        # ✅ Backend Security Claims
        token['company_id'] = user.company.id if user.company else None
        token['role'] = user.role.id if user.role else None

        return token

    def validate(self, attrs):
        data = super().validate(attrs)

        # ✅ Frontend Convenience Payload
        data["user"] = {
            "email": self.user.email,
            "role": self.user.role.name if self.user.role else None,
            "company": self.user.company.name if self.user.company else None
        }

        return data