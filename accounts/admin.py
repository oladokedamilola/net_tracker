# accounts/admin.py
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import (
    User,
    PasswordResetToken,
    PasswordResetAttempt,
    ManagerProfile,
    IdentityVerification,
    NINRecord,
    BVNRecord,
)


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    # Displayed columns
    list_display = (
        'email', 'username', 'first_name', 'last_name', 'role',
        'is_email_verified', 'is_identity_verified', 'is_staff', 'is_active'
    )
    list_filter = ('role', 'is_email_verified', 'is_identity_verified', 'is_staff', 'is_active')
    search_fields = ('email', 'username', 'first_name', 'last_name')
    ordering = ('email',)

    # Form field grouping
    fieldsets = (
        (None, {'fields': ('email', 'username', 'password')}),
        ('Personal Info', {'fields': ('first_name', 'last_name', 'date_of_birth', 'profile_image', 'role')}),
        ('Verification', {'fields': ('is_email_verified', 'is_identity_verified', 'email_verification_token', 'email_verification_expiry')}),
        ('Permissions', {'fields': ('is_staff', 'is_active', 'is_superuser', 'groups', 'user_permissions')}),
        ('Important Dates', {'fields': ('last_login', 'date_joined')}),
    )

    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('email', 'username', 'first_name', 'last_name', 'password1', 'password2', 'role', 'is_staff', 'is_active')
        }),
    )


@admin.register(PasswordResetToken)
class PasswordResetTokenAdmin(admin.ModelAdmin):
    list_display = ('user', 'token', 'created_at', 'used', 'is_expired')
    list_filter = ('used', 'created_at')
    search_fields = ('user__email', 'token')


@admin.register(PasswordResetAttempt)
class PasswordResetAttemptAdmin(admin.ModelAdmin):
    list_display = ('user', 'created_at')
    list_filter = ('created_at',)
    search_fields = ('user__email',)


@admin.register(ManagerProfile)
class ManagerProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'company_name', 'position')
    search_fields = ('user__email', 'company_name', 'position')


@admin.register(IdentityVerification)
class IdentityVerificationAdmin(admin.ModelAdmin):
    list_display = ('user', 'id_type', 'id_value', 'verified', 'verified_at', 'attempts', 'created_at')
    list_filter = ('id_type', 'verified', 'created_at')
    search_fields = ('user__email', 'id_value')


@admin.register(NINRecord)
class NINRecordAdmin(admin.ModelAdmin):
    list_display = ('nin', 'first_name', 'middle_name', 'last_name', 'date_of_birth')
    search_fields = ('nin', 'first_name', 'last_name')


@admin.register(BVNRecord)
class BVNRecordAdmin(admin.ModelAdmin):
    list_display = ('bvn', 'first_name', 'middle_name', 'last_name', 'date_of_birth')
    search_fields = ('bvn', 'first_name', 'last_name')
