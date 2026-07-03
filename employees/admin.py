from django.contrib import admin
from .models import Employee, Department

@admin.register(Department)
class DepartmentAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'description', 'created_at')
    search_fields = ('name',)
    ordering = ('name',)


@admin.register(Employee)
class EmployeeAdmin(admin.ModelAdmin):
    # What to display in the list page
    list_display = (
        'employee_id_display', 
        'name', 
        'email', 
        'phone', 
        'department', 
        'designation', 
        'status', 
        'joining_date'
    )
    
    # Enable filtering on the right sidebar
    list_filter = ('department', 'status', 'joining_date')
    
    # Enable search by these fields
    search_fields = ('name', 'email', 'designation')
    
    # Default ordering
    ordering = ('-created_at',)
    
    # Read-only fields in edit form
    readonly_fields = ('created_at', 'updated_at')
    
    # Show fields grouped in the details editor
    fieldsets = (
        ('Personal Info', {
            'fields': ('name', 'email', 'phone')
        }),
        ('Professional Info', {
            'fields': ('department', 'designation', 'salary', 'joining_date', 'status')
        }),
        ('Metadata', {
            'classes': ('collapse',),
            'fields': ('created_at', 'updated_at')
        })
    )

    def employee_id_display(self, obj):
        return obj.employee_id
    employee_id_display.short_description = 'Employee ID'
