from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth.models import User
from datetime import date
from .models import Department, Employee

class EmployeeManagementTests(TestCase):
    def setUp(self):
        # 1. Create a test user for auth views
        self.username = 'testadmin'
        self.password = 'securepwd123'
        self.user = User.objects.create_superuser(
            username=self.username,
            email='admin@example.com',
            password=self.password
        )
        
        # 2. Retrieve or create test departments
        self.dept_eng, _ = Department.objects.get_or_create(
            name='Engineering', 
            defaults={'description': 'Test engineering department'}
        )
        self.dept_hr, _ = Department.objects.get_or_create(
            name='Human Resources', 
            defaults={'description': 'Test HR department'}
        )
        
        # 3. Create a test employee
        self.employee = Employee.objects.create(
            name='John Doe',
            email='john.doe@example.com',
            phone='+1 555-0199',
            department=self.dept_eng,
            designation='Software Engineer',
            salary=85000.00,
            joining_date=date(2026, 1, 15),
            status='Active'
        )
        
        # 4. Initialize Django test client
        self.client = Client()

    def test_model_employee_id_property(self):
        """Test that the employee_id custom property formats correctly."""
        self.assertEqual(self.employee.employee_id, f"EMP-{self.employee.id:04d}")

    def test_unauthenticated_redirects(self):
        """Test that unauthenticated requests redirect to the login page."""
        url_names = [
            ('dashboard', None),
            ('employee_list', None),
            ('employee_create', None),
            ('employee_detail', (self.employee.pk,)),
            ('employee_update', (self.employee.pk,)),
            ('employee_search', None),
        ]
        for name, args in url_names:
            url = reverse(name, args=args)
            response = self.client.get(url)
            self.assertRedirects(response, f"/login/?next={url}")

    def test_authenticated_dashboard(self):
        """Test that dashboard view renders stats correctly for logged-in users."""
        self.client.login(username=self.username, password=self.password)
        
        response = self.client.get(reverse('dashboard'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Welcome back')
        self.assertEqual(response.context['total_employees'], 1)
        self.assertEqual(response.context['total_departments'], 5)
        self.assertEqual(response.context['active_employees'], 1)

    def test_employee_create_view_valid_post(self):
        """Test creating a new employee with valid data."""
        self.client.login(username=self.username, password=self.password)
        
        create_url = reverse('employee_create')
        post_data = {
            'name': 'Jane Smith',
            'email': 'jane.smith@example.com',
            'phone': '+1 555-0210',
            'department': self.dept_hr.id,
            'designation': 'HR Manager',
            'salary': 72000.00,
            'joining_date': '2026-03-01',
            'status': 'Active'
        }
        
        response = self.client.post(create_url, post_data)
        # Should redirect to employee list
        self.assertRedirects(response, reverse('employee_list'))
        # Should be created in DB
        self.assertTrue(Employee.objects.filter(email='jane.smith@example.com').exists())

    def test_employee_create_view_invalid_salary(self):
        """Test that form rejects invalid salary values (e.g. negative numbers)."""
        self.client.login(username=self.username, password=self.password)
        
        create_url = reverse('employee_create')
        post_data = {
            'name': 'Bad Salary Employee',
            'email': 'bad.salary@example.com',
            'phone': '+1 555-0000',
            'department': self.dept_eng.id,
            'designation': 'Developer',
            'salary': -5000.00,  # Negative salary is invalid
            'joining_date': '2026-03-01',
            'status': 'Active'
        }
        
        response = self.client.post(create_url, post_data)
        self.assertEqual(response.status_code, 200)  # Renders form again with errors
        form = response.context['form']
        self.assertFalse(form.is_valid())
        self.assertIn('salary', form.errors)

    def test_employee_update_view(self):
        """Test updating an employee's details."""
        self.client.login(username=self.username, password=self.password)
        
        update_url = reverse('employee_update', args=[self.employee.pk])
        post_data = {
            'name': 'John Doe Updated',
            'email': 'john.doe@example.com', # Keeping same email
            'phone': '+1 555-9999',  # Updated phone
            'department': self.dept_eng.id,
            'designation': 'Senior Software Engineer',  # Updated designation
            'salary': 95000.00,  # Updated salary
            'joining_date': '2026-01-15',
            'status': 'Active'
        }
        
        response = self.client.post(update_url, post_data)
        self.assertRedirects(response, reverse('employee_detail', args=[self.employee.pk]))
        
        # Verify changes in DB
        self.employee.refresh_from_db()
        self.assertEqual(self.employee.name, 'John Doe Updated')
        self.assertEqual(self.employee.designation, 'Senior Software Engineer')
        self.assertEqual(self.employee.phone, '+1 555-9999')
        self.assertEqual(float(self.employee.salary), 95000.00)

    def test_employee_search_view(self):
        """Test searching by name and designation using Django ORM Q filters."""
        self.client.login(username=self.username, password=self.password)
        
        search_url = reverse('employee_search')
        
        # Search by name
        response = self.client.get(search_url, {'name': 'John'})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'John Doe')
        
        # Search by designation
        response = self.client.get(search_url, {'designation': 'Engineer'})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'John Doe')
        
        # Search by unmatched term
        response = self.client.get(search_url, {'name': 'Alice'})
        self.assertEqual(response.status_code, 200)
        self.assertNotContains(response, 'John Doe')
        self.assertContains(response, 'No employees matched your search query')

    def test_employee_delete_view_post(self):
        """Test deleting an employee via a POST request."""
        self.client.login(username=self.username, password=self.password)
        
        delete_url = reverse('employee_delete', args=[self.employee.pk])
        response = self.client.post(delete_url)
        self.assertRedirects(response, reverse('employee_list'))
        # Should not exist in DB
        self.assertFalse(Employee.objects.filter(pk=self.employee.pk).exists())
