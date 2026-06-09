# Institute Management System

A clean, role-based web application built with **Python + Django + MySQL** to manage institute operations across Admin, Staff, and Student modules.

---

## Features

| Module | Capabilities |
|--------|-------------|
| **Admin** | Full CRUD on Students, Staff, Departments; dashboard with stats |
| **Staff** | View student records; personal profile dashboard |
| **Student** | Personal profile and academic detail view |

- Role-based access control (Admin / Staff / Student)
- Django ORM with MySQL backend (SQLite for dev/demo)
- MVT architecture (Models → Views → Templates)
- Search & filter on all list pages
- Clean, minimal Bootstrap 5 UI

---

## Project Structure

```
institute_mgmt/
├── institute_mgmt/          # Project config
│   ├── settings.py
│   └── urls.py
├── core/                    # Main application
│   ├── models.py            # Department, Staff, Student, UserRole
│   ├── views.py             # All CRUD views
│   ├── forms.py             # Django ModelForms
│   ├── urls.py              # URL routing
│   ├── decorators.py        # Role-based access decorators
│   ├── admin.py             # Django admin registration
│   └── management/
│       └── commands/
│           └── seed_data.py # Demo data loader
├── templates/core/          # All HTML templates (MVT)
└── manage.py
```

---

## Quick Start

### 1. Install dependencies
```bash
pip install django mysqlclient
```

### 2. Configure MySQL (in settings.py)
```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.mysql',
        'NAME': 'institute_db',
        'USER': 'root',
        'PASSWORD': 'your_password',
        'HOST': 'localhost',
        'PORT': '3306',
    }
}
```

Create the database first:
```sql
CREATE DATABASE institute_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

### 3. Run migrations
```bash
python manage.py makemigrations
python manage.py migrate
```

### 4. Seed demo data
```bash
python manage.py seed_data
```

### 5. Start the server
```bash
python manage.py runserver
```

Visit: `http://127.0.0.1:8000`

---

## Demo Credentials

| Role    | Username        | Password    |
|---------|-----------------|-------------|
| Admin   | `admin`         | `admin123`  |
| Staff   | `rama.krishna`  | `staff123`  |
| Student | `arjun.reddy`   | `student123`|

---

## Models

```
Department      → name, code, description
Staff           → OneToOne(User), staff_id, department, role, phone, date_joined, status
Student         → OneToOne(User), roll_number, department, year_of_study, gender, dob, guardian, status
UserRole        → OneToOne(User), role (admin/staff/student)
```

## Role-Based Access Summary

| Action             | Admin | Staff | Student |
|--------------------|:-----:|:-----:|:-------:|
| Dashboard          | ✓     | ✓     | ✓       |
| View students      | ✓     | ✓     | —       |
| CRUD students      | ✓     | —     | —       |
| CRUD staff         | ✓     | —     | —       |
| CRUD departments   | ✓     | —     | —       |
| Own profile        | ✓     | ✓     | ✓       |
