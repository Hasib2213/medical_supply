"""Django admin configuration for accounts app"""
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from accounts.models import CustomUser, Address, UserAuditLog

@admin.register(CustomUser)
class CustomUserAdmin(BaseUserAdmin):
    list_display = ('email', 'first_name', 'last_name', 'user_type', 'is_staff', 'created_at')
    list_filter = ('user_type', 'is_staff', 'is_superuser', 'created_at')
    search_fields = ('email', 'first_name', 'last_name')
    readonly_fields = ('created_at', 'updated_at')
    
    fieldsets = (
        ('Personal Info', {
            'fields': ('email', 'first_name', 'last_name', 'phone_number')
        }),
        ('Account Type', {
            'fields': ('user_type', 'is_staff', 'is_superuser')
        }),
        ('Business Info', {
            'fields': ('company_name', 'tax_id'),
            'classes': ('collapse',)
        }),
        ('Verification', {
            'fields': ('is_email_verified', 'is_phone_verified'),
        }),
        ('Dates', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(Address)
class AddressAdmin(admin.ModelAdmin):
    list_display = ('user', 'address_type', 'city', 'state_province', 'country', 'is_default')
    list_filter = ('address_type', 'country', 'is_default')
    search_fields = ('user__email', 'city', 'street_address')
    readonly_fields = ('created_at', 'updated_at')


@admin.register(UserAuditLog)
class UserAuditLogAdmin(admin.ModelAdmin):
    list_display = ('user', 'action', 'is_success', 'created_at', 'ip_address')
    list_filter = ('action', 'is_success', 'created_at')
    search_fields = ('user__email', 'action')
    readonly_fields = ('created_at', 'user', 'action', 'ip_address')
    
    def has_add_permission(self, request):
        return False
    
    def has_delete_permission(self, request):
        return False