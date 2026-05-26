from django.contrib import admin
from .models import Organization, Membership

@admin.register(Organization)
class OrgAdmin(admin.ModelAdmin):
    list_display = ("name", "slug", "plan", "owner", "created_at")
    search_fields = ("name", "slug")
    prepopulated_fields = {"slug": ("name",)}

@admin.register(Membership)
class MembershipAdmin(admin.ModelAdmin):
    list_display = ("organization", "user", "role")
    list_filter = ("role",)
