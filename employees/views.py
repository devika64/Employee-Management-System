from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q
from .models import Employee, Department
from .forms import EmployeeForm

def root_redirect(request):
    """Redirect root path to login or dashboard depending on auth status."""
    if request.user.is_authenticated:
        return redirect('dashboard')
    return redirect('login')


@login_required
def dashboard(request):
    """Dashboard view displaying counts and recent employees."""
    total_employees = Employee.objects.count()
    total_departments = Department.objects.count()
    active_employees = Employee.objects.filter(status='Active').count()
    inactive_employees = Employee.objects.filter(status='Inactive').count()
    
    # Get 5 most recent employees
    recent_employees = Employee.objects.all().order_by('-created_at')[:5]
    
    context = {
        'total_employees': total_employees,
        'total_departments': total_departments,
        'active_employees': active_employees,
        'inactive_employees': inactive_employees,
        'recent_employees': recent_employees,
    }
    return render(request, 'employees/dashboard.html', context)


@login_required
def employee_list(request):
    """View to list all employees with pagination."""
    employee_query = Employee.objects.all()
    
    # Filter by department if requested
    dept_id = request.GET.get('department')
    if dept_id:
        employee_query = employee_query.filter(department_id=dept_id)
        
    # Filter by status if requested
    status = request.GET.get('status')
    if status in ['Active', 'Inactive']:
        employee_query = employee_query.filter(status=status)
        
    # Pagination
    paginator = Paginator(employee_query, 10)  # Show 10 employees per page
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    departments = Department.objects.all()
    
    context = {
        'page_obj': page_obj,
        'departments': departments,
        'selected_dept': int(dept_id) if dept_id and dept_id.isdigit() else None,
        'selected_status': status,
    }
    return render(request, 'employees/employee_list.html', context)


@login_required
def employee_detail(request, pk):
    """View to display details of a specific employee."""
    employee = get_object_or_404(Employee, pk=pk)
    return render(request, 'employees/employee_detail.html', {'employee': employee})


@login_required
def employee_create(request):
    """View to handle adding a new employee."""
    if request.method == 'POST':
        form = EmployeeForm(request.POST)
        if form.is_valid():
            employee = form.save()
            messages.success(request, f"Employee {employee.name} was successfully added!")
            return redirect('employee_list')
        else:
            messages.error(request, "Failed to add employee. Please correct the errors below.")
    else:
        form = EmployeeForm()
        
    return render(request, 'employees/employee_form.html', {
        'form': form,
        'title': 'Add Employee',
        'button_text': 'Add Employee'
    })


@login_required
def employee_update(request, pk):
    """View to handle updating an existing employee's details."""
    employee = get_object_or_404(Employee, pk=pk)
    if request.method == 'POST':
        form = EmployeeForm(request.POST, instance=employee)
        if form.is_valid():
            form.save()
            messages.success(request, f"Employee {employee.name}'s details were successfully updated!")
            return redirect('employee_detail', pk=employee.pk)
        else:
            messages.error(request, "Failed to update employee details. Please correct the errors below.")
    else:
        form = EmployeeForm(instance=employee)
        
    return render(request, 'employees/employee_form.html', {
        'form': form,
        'title': f'Edit Employee: {employee.name}',
        'button_text': 'Save Changes',
        'employee': employee
    })


@login_required
def employee_delete(request, pk):
    """View to handle deleting an employee (POST requests only)."""
    employee = get_object_or_404(Employee, pk=pk)
    if request.method == 'POST':
        name = employee.name
        employee.delete()
        messages.success(request, f"Employee {name} was successfully deleted.")
        return redirect('employee_list')
    messages.error(request, "Invalid request method for employee deletion.")
    return redirect('employee_list')


@login_required
def employee_search(request):
    """Advanced search view to search employees by multiple fields using Django ORM."""
    departments = Department.objects.all()
    results = None
    searched = False
    
    # Get parameters
    name = request.GET.get('name', '').strip()
    email = request.GET.get('email', '').strip()
    dept_id = request.GET.get('department', '').strip()
    designation = request.GET.get('designation', '').strip()
    
    # Check if any search parameter was provided
    if name or email or dept_id or designation:
        searched = True
        filters = Q()
        if name:
            filters &= Q(name__icontains=name)
        if email:
            filters &= Q(email__icontains=email)
        if dept_id:
            filters &= Q(department_id=dept_id)
        if designation:
            filters &= Q(designation__icontains=designation)
            
        results = Employee.objects.filter(filters)
        
    context = {
        'departments': departments,
        'results': results,
        'searched': searched,
        'name': name,
        'email': email,
        'selected_dept': int(dept_id) if dept_id and dept_id.isdigit() else None,
        'designation': designation,
    }
    return render(request, 'employees/employee_search.html', context)
