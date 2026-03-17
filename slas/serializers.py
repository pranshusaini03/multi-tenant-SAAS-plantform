from rest_framework import serializers
from .models import SLA

class SLASerializer(serializers.ModelSerializer):
    class Meta:
        model = SLA
        fields = "__all__" 
        read_only_fields = ['id','company', 'created_at', 'updated_at']