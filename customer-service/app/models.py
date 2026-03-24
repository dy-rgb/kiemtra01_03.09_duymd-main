from django.db import models
from django.contrib.auth.models import AbstractUser
import uuid

class Customer(AbstractUser):
    """
    Custom user model extending Django's AbstractUser
    Represents a customer account in the system
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    phone = models.CharField(max_length=20, blank=True, null=True)
    address = models.TextField(blank=True, null=True)
    city = models.CharField(max_length=100, blank=True, null=True)
    country = models.CharField(max_length=100, blank=True, null=True)
    postal_code = models.CharField(max_length=20, blank=True, null=True)
    cart_initialized = models.BooleanField(default=False, help_text="Whether cart was initialized in cart-service")
    cart_service_id = models.CharField(max_length=255, blank=True, null=True, help_text="Cart ID from cart-service")
    is_verified = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Customer'
        verbose_name_plural = 'Customers'

    def __str__(self):
        return f"{self.first_name} {self.last_name} ({self.email})"


class SearchHistory(models.Model):
    """Search history tracking for analytics"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE, related_name='search_history')
    query = models.CharField(max_length=255)
    results_count = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['customer', '-created_at']),
        ]

    def __str__(self):
        return f"{self.customer.email} - {self.query}"
