from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import Customer, SearchHistory


@admin.register(Customer)
class CustomerAdmin(BaseUserAdmin):
    list_display = ('username', 'email', 'first_name', 'last_name', 'is_verified', 'cart_initialized', 'created_at')
    list_filter = ('is_verified', 'cart_initialized', 'is_active', 'created_at')
    search_fields = ('username', 'email', 'first_name', 'last_name', 'phone')
    
    fieldsets = BaseUserAdmin.fieldsets + (
        ('Customer Information', {
            'fields': ('phone', 'address', 'city', 'country', 'postal_code')
        }),
        ('Cart Status', {
            'fields': ('cart_initialized', 'cart_service_id', 'is_verified'),
            'classes': ('collapse',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(SearchHistory)
class SearchHistoryAdmin(admin.ModelAdmin):
    list_display = ('customer_email', 'query', 'results_count', 'created_at')
    list_filter = ('created_at', 'results_count')
    search_fields = ('customer__email', 'query')
    readonly_fields = ('id', 'customer', 'query', 'results_count', 'created_at')
    
    def customer_email(self, obj):
        return obj.customer.email
    customer_email.short_description = 'Customer Email'
    
    def has_add_permission(self, request):
        return False
    
    def has_delete_permission(self, request, obj=None):
        return False
