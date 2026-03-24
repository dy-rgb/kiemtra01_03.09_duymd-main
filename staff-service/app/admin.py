from django.contrib import admin
from .models import Staff, ImportLog


@admin.register(Staff)
class StaffAdmin(admin.ModelAdmin):
    list_display = ('username', 'full_name', 'email', 'role', 'is_active', 'created_at')
    list_filter = ('role', 'is_active', 'created_at')
    search_fields = ('username', 'full_name', 'email')
    readonly_fields = ('created_at', 'updated_at')
    fieldsets = (
        ('Personal Information', {
            'fields': ('username', 'email', 'full_name')
        }),
        ('Access Control', {
            'fields': ('role', 'is_active')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(ImportLog)
class ImportLogAdmin(admin.ModelAdmin):
    list_display = ('id', 'staff_name', 'service_type', 'product_name', 'quantity', 'status', 'created_at')
    list_filter = ('service_type', 'status', 'created_at', 'staff__role')
    search_fields = ('product_name', 'staff__full_name', 'staff__username')
    readonly_fields = ('staff', 'service_type', 'product_id', 'product_name', 'quantity', 
                       'api_response', 'created_at', 'updated_at')
    fieldsets = (
        ('Import Details', {
            'fields': ('staff', 'service_type', 'product_id', 'product_name', 'quantity')
        }),
        ('Status & Response', {
            'fields': ('status', 'api_response')
        }),
        ('Notes', {
            'fields': ('notes',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def has_add_permission(self, request):
        # Import logs should only be created via API
        return False
    
    def has_delete_permission(self, request, obj=None):
        # Keep import logs for audit trail
        return False
    
    def staff_name(self, obj):
        return f"{obj.staff.full_name} ({obj.staff.username})"
    staff_name.short_description = 'Staff Member'
