from django.contrib import admin
from .models import Department, Staff, Student, UserRole


@admin.register(Department)
class DepartmentAdmin(admin.ModelAdmin):
    list_display = ['code', 'name', 'created_at']
    search_fields = ['name', 'code']


@admin.register(Staff)
class StaffAdmin(admin.ModelAdmin):
    list_display = ['staff_id', 'get_name', 'department', 'role', 'status']
    list_filter = ['department', 'role', 'status']
    search_fields = ['staff_id', 'user__first_name', 'user__last_name']

    def get_name(self, obj):
        return obj.user.get_full_name()
    get_name.short_description = 'Name'


@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ['roll_number', 'get_name', 'department', 'year_of_study', 'status']
    list_filter = ['department', 'year_of_study', 'status']
    search_fields = ['roll_number', 'user__first_name', 'user__last_name']

    def get_name(self, obj):
        return obj.user.get_full_name()
    get_name.short_description = 'Name'


@admin.register(UserRole)
class UserRoleAdmin(admin.ModelAdmin):
    list_display = ['user', 'role']
    list_filter = ['role']
