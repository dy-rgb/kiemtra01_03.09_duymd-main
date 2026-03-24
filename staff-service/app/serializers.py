from rest_framework import serializers
from .models import Staff, ImportLog


class StaffSerializer(serializers.ModelSerializer):
    class Meta:
        model = Staff
        fields = ['id', 'username', 'email', 'full_name', 'role', 'is_active', 'created_at', 'updated_at']
        read_only_fields = ['id', 'created_at', 'updated_at']


class ImportLogSerializer(serializers.ModelSerializer):
    staff_name = serializers.CharField(source='staff.full_name', read_only=True)
    staff_role = serializers.CharField(source='staff.role', read_only=True)

    class Meta:
        model = ImportLog
        fields = [
            'id', 'staff', 'staff_name', 'staff_role', 'service_type', 
            'product_id', 'product_name', 'quantity', 'status', 
            'notes', 'api_response', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'status', 'api_response', 'created_at', 'updated_at']


class InventoryImportSerializer(serializers.Serializer):
    """Serializer for inventory import requests"""
    staff_id = serializers.IntegerField()
    service_type = serializers.ChoiceField(choices=['laptop', 'mobile'])
    product_id = serializers.IntegerField()
    product_name = serializers.CharField(max_length=255)
    quantity = serializers.IntegerField(min_value=1)
    notes = serializers.CharField(required=False, allow_blank=True)
