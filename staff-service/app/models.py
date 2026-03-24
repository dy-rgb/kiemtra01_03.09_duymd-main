from django.db import models
from django.core.validators import MinValueValidator

class Staff(models.Model):
    ROLE_CHOICES = [
        ('warehouse_manager', 'Warehouse Manager'),
        ('warehouse_staff', 'Warehouse Staff'),
        ('checker', 'Checker'),
    ]

    username = models.CharField(max_length=100, unique=True)
    email = models.EmailField(unique=True)
    full_name = models.CharField(max_length=255)
    role = models.CharField(max_length=50, choices=ROLE_CHOICES)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.full_name} ({self.role})"

    class Meta:
        ordering = ['-created_at']


class ImportLog(models.Model):
    SERVICE_CHOICES = [
        ('laptop', 'Laptop Service'),
        ('mobile', 'Mobile Service'),
    ]

    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('success', 'Success'),
        ('failed', 'Failed'),
    ]

    staff = models.ForeignKey(Staff, on_delete=models.CASCADE, related_name='import_logs')
    service_type = models.CharField(max_length=50, choices=SERVICE_CHOICES)
    product_id = models.IntegerField()
    product_name = models.CharField(max_length=255)
    quantity = models.IntegerField(validators=[MinValueValidator(1)])
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    notes = models.TextField(blank=True, null=True)
    api_response = models.JSONField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.service_type.upper()} - {self.product_name} ({self.quantity})"

    class Meta:
        ordering = ['-created_at']
