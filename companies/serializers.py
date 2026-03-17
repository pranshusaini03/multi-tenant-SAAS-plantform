from rest_framework import serializers

from companies.models import Companies


class CompanySerializer(serializers.ModelSerializer):
    class Meta:
        model = Companies
        fields = ['id', 'name', 'industry', 'created_at']

        read_only_fields = [
            "id",
            "created_at"
        ]
