from django.contrib import admin
from .models import Email

@admin.register(Email)
class EmailAdmin(admin.ModelAdmin):
    list_display = ['id', 'subject', 'sender', 'recipient_email', 'status', 'created_at', 'sent_at', 'is_confirmation']
    list_filter = ['status', 'is_confirmation', 'created_at', 'sent_at']
    search_fields = ['subject', 'recipient_email', 'sender__email']
    readonly_fields = ['id', 'created_at', 'sent_at', 'confirmed_at', 'error_message']
    fieldsets = (
        ('Basic Info', {'fields': ('id', 'sender', 'subject')}),
        ('Recipient', {'fields': ('recipient_email', 'recipient_name')}),
        ('Content', {'fields': ('body',)}),
        ('Status', {'fields': ('status', 'error_message')}),
        ('Timestamps', {'fields': ('created_at', 'sent_at', 'confirmed_at')}),
        ('Confirmation', {'fields': ('is_confirmation', 'parent_email')}),
    )
    
    def has_add_permission(self, request):
        """Disable direct creation in admin"""
        return False
