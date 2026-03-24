from rest_framework import serializers
from .models import Laptop


class LaptopSerializer(serializers.ModelSerializer):
    class Meta:
        model = Laptop
        fields = ['id', 'name', 'brand', 'price', 'stock_quantity', 'cpu', 'ram', 'created_at', 'updated_at']
        read_only_fields = ['id', 'created_at', 'updated_at']
