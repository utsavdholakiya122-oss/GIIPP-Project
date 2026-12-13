from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import User, CandidateProfile, PartnerProfile


@admin.register(User)
class GIIPPUserAdmin(UserAdmin):
    list_display = ("email", "username", "role", "is_active", "is_staff", "date_joined")
    list_filter = ("role", "is_active", "is_staff")
    search_fields = ("email", "username")
    fieldsets = UserAdmin.fieldsets + (("GIIPP", {"fields": ("role",)}),)
    add_fieldsets = UserAdmin.add_fieldsets + (("GIIPP", {"fields": ("email", "role")}),)


@admin.register(CandidateProfile)
class CandidateProfileAdmin(admin.ModelAdmin):
    list_display = ("full_name", "user", "programme", "university", "status", "visibility", "created_at")
    list_filter = ("status", "visibility")
    search_fields = ("full_name", "user__email", "programme", "university", "skills")


@admin.register(PartnerProfile)
class PartnerProfileAdmin(admin.ModelAdmin):
    list_display = ("company_name", "contact_person", "user", "organisation_type", "industry", "is_verified", "created_at")
    list_filter = ("organisation_type", "is_verified")
    search_fields = ("company_name", "contact_person", "user__email")
    actions = ["mark_verified"]

    @admin.action(description="Mark selected partners as verified")
    def mark_verified(self, request, queryset):
        queryset.update(is_verified=True)