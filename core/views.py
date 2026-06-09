from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib import messages
from django.db.models import Q, Count
from .models import Staff, Student, Department, UserRole
from .forms import (
    LoginForm, DepartmentForm,
    StaffUserForm, StaffProfileForm,
    StudentUserForm, StudentProfileForm
)
from .decorators import admin_required, role_required


# ─── Auth ────────────────────────────────────────────────────────────────────

def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    form = LoginForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = authenticate(
            request,
            username=form.cleaned_data['username'],
            password=form.cleaned_data['password']
        )
        if user:
            login(request, user)
            return redirect('dashboard')
        messages.error(request, 'Invalid username or password.')
    return render(request, 'core/login.html', {'form': form})


@login_required
def logout_view(request):
    logout(request)
    return redirect('login')


# ─── Dashboard ───────────────────────────────────────────────────────────────

@login_required
def dashboard(request):
    role = getattr(getattr(request.user, 'role', None), 'role', None)
    ctx = {'role': role}

    if role == 'admin':
        ctx.update({
            'total_students': Student.objects.count(),
            'total_staff': Staff.objects.count(),
            'total_departments': Department.objects.count(),
            'active_students': Student.objects.filter(status='active').count(),
            'active_staff': Staff.objects.filter(status='active').count(),
            'recent_students': Student.objects.select_related('user', 'department').order_by('-created_at')[:5],
            'recent_staff': Staff.objects.select_related('user', 'department').order_by('-created_at')[:5],
            'dept_stats': Department.objects.annotate(
                student_count=Count('student'),
                staff_count=Count('staff')
            ),
        })
    elif role == 'staff':
        ctx['profile'] = get_object_or_404(Staff, user=request.user)
    elif role == 'student':
        ctx['profile'] = get_object_or_404(Student, user=request.user)

    return render(request, 'core/dashboard.html', ctx)


# ─── Departments ─────────────────────────────────────────────────────────────

@login_required
@admin_required
def department_list(request):
    q = request.GET.get('q', '')
    depts = Department.objects.annotate(
        student_count=Count('student'),
        staff_count=Count('staff')
    )
    if q:
        depts = depts.filter(Q(name__icontains=q) | Q(code__icontains=q))
    return render(request, 'core/department_list.html', {'departments': depts, 'q': q})


@login_required
@admin_required
def department_create(request):
    form = DepartmentForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Department created successfully.')
        return redirect('department_list')
    return render(request, 'core/department_form.html', {'form': form, 'action': 'Create'})


@login_required
@admin_required
def department_edit(request, pk):
    dept = get_object_or_404(Department, pk=pk)
    form = DepartmentForm(request.POST or None, instance=dept)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Department updated successfully.')
        return redirect('department_list')
    return render(request, 'core/department_form.html', {'form': form, 'action': 'Edit', 'obj': dept})


@login_required
@admin_required
def department_delete(request, pk):
    dept = get_object_or_404(Department, pk=pk)
    if request.method == 'POST':
        dept.delete()
        messages.success(request, 'Department deleted.')
        return redirect('department_list')
    return render(request, 'core/confirm_delete.html', {'obj': dept, 'type': 'Department'})


# ─── Staff ───────────────────────────────────────────────────────────────────

@login_required
@admin_required
def staff_list(request):
    q = request.GET.get('q', '')
    dept = request.GET.get('dept', '')
    staff_qs = Staff.objects.select_related('user', 'department')
    if q:
        staff_qs = staff_qs.filter(
            Q(user__first_name__icontains=q) | Q(user__last_name__icontains=q) |
            Q(staff_id__icontains=q) | Q(user__email__icontains=q)
        )
    if dept:
        staff_qs = staff_qs.filter(department_id=dept)
    departments = Department.objects.all()
    return render(request, 'core/staff_list.html', {
        'staff_list': staff_qs, 'departments': departments, 'q': q, 'selected_dept': dept
    })


@login_required
@admin_required
def staff_create(request):
    user_form = StaffUserForm(request.POST or None)
    profile_form = StaffProfileForm(request.POST or None)
    if request.method == 'POST' and user_form.is_valid() and profile_form.is_valid():
        user = user_form.save(commit=False)
        user.set_password(user_form.cleaned_data['password'])
        user.save()
        UserRole.objects.create(user=user, role='staff')
        staff = profile_form.save(commit=False)
        staff.user = user
        staff.save()
        messages.success(request, f'Staff member {user.get_full_name()} created.')
        return redirect('staff_list')
    return render(request, 'core/staff_form.html', {
        'user_form': user_form, 'profile_form': profile_form, 'action': 'Create'
    })


@login_required
@admin_required
def staff_detail(request, pk):
    staff = get_object_or_404(Staff.objects.select_related('user', 'department'), pk=pk)
    return render(request, 'core/staff_detail.html', {'staff': staff})


@login_required
@admin_required
def staff_edit(request, pk):
    staff = get_object_or_404(Staff, pk=pk)
    user_form = StaffUserForm(request.POST or None, instance=staff.user)
    profile_form = StaffProfileForm(request.POST or None, instance=staff)
    if request.method == 'POST' and user_form.is_valid() and profile_form.is_valid():
        user = user_form.save(commit=False)
        pwd = user_form.cleaned_data.get('password')
        if pwd:
            user.set_password(pwd)
        user.save()
        profile_form.save()
        messages.success(request, 'Staff record updated.')
        return redirect('staff_list')
    return render(request, 'core/staff_form.html', {
        'user_form': user_form, 'profile_form': profile_form, 'action': 'Edit', 'obj': staff
    })


@login_required
@admin_required
def staff_delete(request, pk):
    staff = get_object_or_404(Staff, pk=pk)
    if request.method == 'POST':
        staff.user.delete()  # cascades to Staff via OneToOne
        messages.success(request, 'Staff record deleted.')
        return redirect('staff_list')
    return render(request, 'core/confirm_delete.html', {'obj': staff, 'type': 'Staff'})


# ─── Students ────────────────────────────────────────────────────────────────

@login_required
@role_required('admin', 'staff')
def student_list(request):
    q = request.GET.get('q', '')
    dept = request.GET.get('dept', '')
    year = request.GET.get('year', '')
    students = Student.objects.select_related('user', 'department')
    if q:
        students = students.filter(
            Q(user__first_name__icontains=q) | Q(user__last_name__icontains=q) |
            Q(roll_number__icontains=q) | Q(user__email__icontains=q)
        )
    if dept:
        students = students.filter(department_id=dept)
    if year:
        students = students.filter(year_of_study=year)
    departments = Department.objects.all()
    return render(request, 'core/student_list.html', {
        'students': students, 'departments': departments,
        'q': q, 'selected_dept': dept, 'selected_year': year
    })


@login_required
@admin_required
def student_create(request):
    user_form = StudentUserForm(request.POST or None)
    profile_form = StudentProfileForm(request.POST or None)
    if request.method == 'POST' and user_form.is_valid() and profile_form.is_valid():
        user = user_form.save(commit=False)
        user.set_password(user_form.cleaned_data['password'])
        user.save()
        UserRole.objects.create(user=user, role='student')
        student = profile_form.save(commit=False)
        student.user = user
        student.save()
        messages.success(request, f'Student {user.get_full_name()} created.')
        return redirect('student_list')
    return render(request, 'core/student_form.html', {
        'user_form': user_form, 'profile_form': profile_form, 'action': 'Create'
    })


@login_required
@role_required('admin', 'staff')
def student_detail(request, pk):
    student = get_object_or_404(Student.objects.select_related('user', 'department'), pk=pk)
    return render(request, 'core/student_detail.html', {'student': student})


@login_required
@admin_required
def student_edit(request, pk):
    student = get_object_or_404(Student, pk=pk)
    user_form = StudentUserForm(request.POST or None, instance=student.user)
    profile_form = StudentProfileForm(request.POST or None, instance=student)
    if request.method == 'POST' and user_form.is_valid() and profile_form.is_valid():
        user = user_form.save(commit=False)
        pwd = user_form.cleaned_data.get('password')
        if pwd:
            user.set_password(pwd)
        user.save()
        profile_form.save()
        messages.success(request, 'Student record updated.')
        return redirect('student_list')
    return render(request, 'core/student_form.html', {
        'user_form': user_form, 'profile_form': profile_form, 'action': 'Edit', 'obj': student
    })


@login_required
@admin_required
def student_delete(request, pk):
    student = get_object_or_404(Student, pk=pk)
    if request.method == 'POST':
        student.user.delete()
        messages.success(request, 'Student record deleted.')
        return redirect('student_list')
    return render(request, 'core/confirm_delete.html', {'obj': student, 'type': 'Student'})
