from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from core.models import Department, Staff, Student, UserRole
from datetime import date


class Command(BaseCommand):
    help = 'Seeds the database with demo data'

    def handle(self, *args, **kwargs):
        self.stdout.write('Seeding data...')

        # Departments
        depts = [
            ('Computer Science Engineering', 'CSE'),
            ('Electronics & Communication', 'ECE'),
            ('Mechanical Engineering', 'MECH'),
            ('Civil Engineering', 'CIVIL'),
            ('Information Technology', 'IT'),
        ]
        dept_objs = {}
        for name, code in depts:
            d, _ = Department.objects.get_or_create(code=code, defaults={'name': name})
            dept_objs[code] = d

        # Admin user
        if not User.objects.filter(username='admin').exists():
            u = User.objects.create_superuser('admin', 'admin@institute.edu', 'admin123', first_name='Admin', last_name='User')
            UserRole.objects.create(user=u, role='admin')
            self.stdout.write('  Created admin / admin123')

        # Staff users
        staff_data = [
            ('Dr. Rama', 'Krishna', 'rama.krishna', 'rama@institute.edu', 'STF001', 'CSE', 'hod'),
            ('Prof. Suresh', 'Kumar', 'suresh.kumar', 'suresh@institute.edu', 'STF002', 'ECE', 'teacher'),
            ('Ms. Priya', 'Sharma', 'priya.sharma', 'priya@institute.edu', 'STF003', 'IT', 'teacher'),
        ]
        for fname, lname, uname, email, sid, dcode, role in staff_data:
            if not User.objects.filter(username=uname).exists():
                u = User.objects.create_user(uname, email, 'staff123', first_name=fname, last_name=lname)
                UserRole.objects.create(user=u, role='staff')
                Staff.objects.create(user=u, staff_id=sid, department=dept_objs[dcode], role=role, date_joined=date(2020, 6, 1), phone='9000000001')
                self.stdout.write(f'  Created staff {uname} / staff123')

        # Student users
        student_data = [
            ('Arjun', 'Reddy', 'arjun.reddy', 'arjun@student.edu', '22CSE001', 'CSE', 3, 'M'),
            ('Sita', 'Devi', 'sita.devi', 'sita@student.edu', '22CSE002', 'CSE', 3, 'F'),
            ('Ravi', 'Teja', 'ravi.teja', 'ravi@student.edu', '22ECE001', 'ECE', 2, 'M'),
            ('Ananya', 'Rao', 'ananya.rao', 'ananya@student.edu', '22IT001', 'IT', 4, 'F'),
        ]
        for fname, lname, uname, email, roll, dcode, year, gender in student_data:
            if not User.objects.filter(username=uname).exists():
                u = User.objects.create_user(uname, email, 'student123', first_name=fname, last_name=lname)
                UserRole.objects.create(user=u, role='student')
                Student.objects.create(
                    user=u, roll_number=roll, department=dept_objs[dcode],
                    year_of_study=year, gender=gender,
                    date_of_birth=date(2002, 1, 15),
                    admission_date=date(2022, 8, 1),
                    phone='9100000001',
                )
                self.stdout.write(f'  Created student {uname} / student123')

        self.stdout.write(self.style.SUCCESS('Seeding complete!'))
