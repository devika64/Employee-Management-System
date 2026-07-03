from django import forms
import re
from .models import Employee, Department

class EmployeeForm(forms.ModelForm):
    class Meta:
        model = Employee
        fields = [
            'name', 
            'email', 
            'phone', 
            'department', 
            'designation', 
            'salary', 
            'joining_date', 
            'status'
        ]
        widgets = {
            'joining_date': forms.DateInput(attrs={'type': 'date'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Populate department choices nicely
        self.fields['department'].queryset = Department.objects.all()
        self.fields['department'].empty_label = "Select Department"

        # Apply Bootstrap classes to fields dynamically
        for field_name, field in self.fields.items():
            if isinstance(field.widget, forms.Select):
                field.widget.attrs.update({'class': 'form-select'})
            elif isinstance(field.widget, forms.CheckboxInput):
                field.widget.attrs.update({'class': 'form-check-input'})
            else:
                field.widget.attrs.update({'class': 'form-control'})

            # Add placeholder text
            if field_name == 'name':
                field.widget.attrs.update({'placeholder': 'Enter full name'})
            elif field_name == 'email':
                field.widget.attrs.update({'placeholder': 'e.g., john.doe@example.com'})
            elif field_name == 'phone':
                field.widget.attrs.update({'placeholder': 'e.g., +1 234-567-8900'})
            elif field_name == 'designation':
                field.widget.attrs.update({'placeholder': 'e.g., Senior Developer'})
            elif field_name == 'salary':
                field.widget.attrs.update({'placeholder': 'e.g., 65000.00'})

    def clean_salary(self):
        salary = self.cleaned_data.get('salary')
        if salary is not None and salary <= 0:
            raise forms.ValidationError("Salary must be a positive decimal number greater than zero.")
        return salary

    def clean_phone(self):
        phone = self.cleaned_data.get('phone')
        # Allow numbers, spaces, dashes, parentheses and a leading plus
        if phone:
            pattern = r'^\+?[0-9\s\-()]{7,20}$'
            if not re.match(pattern, phone):
                raise forms.ValidationError("Please enter a valid phone number (7-20 digits/symbols like + - ( )).")
        return phone
