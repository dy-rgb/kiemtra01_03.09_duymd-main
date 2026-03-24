from rest_framework import serializers
from django.contrib.auth import authenticate
from .models import Customer, SearchHistory


class CustomerRegistrationSerializer(serializers.ModelSerializer):
    """Serializer for customer registration"""
    password = serializers.CharField(write_only=True, min_length=8)
    password_confirm = serializers.CharField(write_only=True, min_length=8)

    class Meta:
        model = Customer
        fields = [
            'id', 'username', 'email', 'password', 'password_confirm',
            'first_name', 'last_name', 'phone', 'address', 'city', 
            'country', 'postal_code', 'created_at'
        ]
        read_only_fields = ['id', 'created_at', 'cart_initialized', 'cart_service_id']
        extra_kwargs = {
            'username': {'required': True},
            'email': {'required': True},
            'first_name': {'required': True},
            'last_name': {'required': True}
        }

    def validate(self, data):
        if data['password'] != data['password_confirm']:
            raise serializers.ValidationError({"password": "Passwords do not match"})
        return data

    def validate_email(self, value):
        if Customer.objects.filter(email=value).exists():
            raise serializers.ValidationError("Email already registered")
        return value

    def validate_username(self, value):
        if Customer.objects.filter(username=value).exists():
            raise serializers.ValidationError("Username already taken")
        return value

    def create(self, validated_data):
        validated_data.pop('password_confirm')
        password = validated_data.pop('password')
        
        customer = Customer.objects.create_user(**validated_data)
        customer.set_password(password)
        customer.save()
        return customer


class CustomerLoginSerializer(serializers.Serializer):
    """Serializer for customer login"""
    username = serializers.CharField()
    password = serializers.CharField(write_only=True)

    def validate(self, data):
        username = data.get('username')
        password = data.get('password')

        user = authenticate(username=username, password=password)
        
        if not user:
            raise serializers.ValidationError("Invalid username or password")
        
        if not user.is_active:
            raise serializers.ValidationError("User account is inactive")
        
        data['user'] = user
        return data


class CustomerSerializer(serializers.ModelSerializer):
    """Serializer for customer profile"""
    class Meta:
        model = Customer
        fields = [
            'id', 'username', 'email', 'first_name', 'last_name',
            'phone', 'address', 'city', 'country', 'postal_code',
            'is_verified', 'cart_initialized', 'cart_service_id',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'cart_initialized', 'cart_service_id', 'created_at', 'updated_at']


class ProductSearchResultSerializer(serializers.Serializer):
    """Serializer for search results"""
    query = serializers.CharField()
    laptops = serializers.ListField()
    mobiles = serializers.ListField()
    total_results = serializers.IntegerField()
    errors = serializers.DictField(required=False)


class SearchHistorySerializer(serializers.ModelSerializer):
    """Serializer for search history"""
    class Meta:
        model = SearchHistory
        fields = ['id', 'query', 'results_count', 'created_at']
        read_only_fields = ['id', 'created_at']
