from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User, Profile

@admin.register(User)
class CustomUserAdmin(UserAdmin):
    list_display = ("email", "username", "role", "is_active", "email_verified")
    list_filter = ("role", "is_active", "email_verified")
    search_fields = ("email", "username")
    fieldsets = UserAdmin.fieldsets + (("Extra", {"fields": ("role", "avatar", "email_verified")}),)

@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "phone", "location", "updated_at")
    search_fields = ("user__email", "location")
    readonly_fields = ("created_at", "updated_at")
