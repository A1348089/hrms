from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import CustomUser, Company

class CustomUserAdmin(UserAdmin):
    model = CustomUser
    list_display = ('username', 'email', 'role', 'company', 'user_code', 'is_verified', 'is_active', 'is_staff')
    list_filter = ('role', 'is_verified', 'is_staff', 'is_superuser', 'company')
    search_fields = ('username', 'email', 'user_code')
    ordering = ('username',)

    fieldsets = UserAdmin.fieldsets + (
        ('Additional Info', {
            'fields': (
                'role',
                'company',
                'user_code',
                'is_verified',
                'employee_id',
                'joining_date',
                'total_experience_years',
            )
        }),
    )

    add_fieldsets = UserAdmin.add_fieldsets + (
        ('Additional Info', {
            'fields': (
                'role',
                'company',
                'user_code',
                'is_verified',
            )
        }),
    )

admin.site.register(CustomUser, CustomUserAdmin)
admin.site.register(Company)
