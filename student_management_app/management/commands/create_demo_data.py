from django.core.management.base import BaseCommand
from django.contrib.auth.hashers import make_password
from student_management_app.models import *
import random
from datetime import datetime, timedelta

class Command(BaseCommand):
    help = 'Create demo data for the student management system'

    def handle(self, *args, **options):
        self.stdout.write(self.style.SUCCESS('Creating demo data...'))
        
        # Create demo courses
        courses_data = [
            {'course_name': 'Computer Science', 'created_at': datetime.now()},
            {'course_name': 'Information Technology', 'created_at': datetime.now()},
            {'course_name': 'Electronics Engineering', 'created_at': datetime.now()},
            {'course_name': 'Mechanical Engineering', 'created_at': datetime.now()},
            {'course_name': 'Civil Engineering', 'created_at': datetime.now()},
        ]
        
        for course_data in courses_data:
            course, created = Courses.objects.get_or_create(
                course_name=course_data['course_name'],
                defaults=course_data
            )
            if created:
                self.stdout.write(f'Created course: {course.course_name}')
        
        # Create session years
        session_years_data = [
            {'session_start_year': '2023-01-01', 'session_end_year': '2023-12-31'},
            {'session_start_year': '2024-01-01', 'session_end_year': '2024-12-31'},
            {'session_start_year': '2025-01-01', 'session_end_year': '2025-12-31'},
        ]
        
        for session_data in session_years_data:
            session, created = SessionYearModel.objects.get_or_create(
                session_start_year=session_data['session_start_year'],
                session_end_year=session_data['session_end_year']
            )
            if created:
                self.stdout.write(f'Created session: {session.session_start_year} - {session.session_end_year}')
        
        # Create demo advisor users
        courses = Courses.objects.all()
        advisor_data = [
            {'username': 'john.doe', 'email': 'john.doe@school.edu', 'first_name': 'John', 'last_name': 'Doe', 'course': courses[0]},
            {'username': 'jane.smith', 'email': 'jane.smith@school.edu', 'first_name': 'Jane', 'last_name': 'Smith', 'course': courses[1]},
            {'username': 'mike.wilson', 'email': 'mike.wilson@school.edu', 'first_name': 'Mike', 'last_name': 'Wilson', 'course': courses[2]},
            {'username': 'sarah.johnson', 'email': 'sarah.johnson@school.edu', 'first_name': 'Sarah', 'last_name': 'Johnson', 'course': courses[3]},
        ]
        
        for advisor_info in advisor_data:
            try:
                user = CustomUser.objects.create(
                    username=advisor_info['username'],
                    email=advisor_info['email'],
                    first_name=advisor_info['first_name'],
                    last_name=advisor_info['last_name'],
                    user_type=2,  # Advisor
                    password=make_password('password123')
                )
                
                advisor = Advisors.objects.create(
                    technical=user,
                    address=f"123 {advisor_info['first_name']} Street, City",
                    department=advisor_info['course']
                )
                self.stdout.write(f'Created advisor: {user.first_name} {user.last_name}')
            except Exception as e:
                self.stdout.write(f'Advisor {advisor_info["username"]} already exists or error: {e}')
        
        # Create subjects
        subjects_data = [
            {'subject_name': 'Data Structures', 'course': courses[0]},
            {'subject_name': 'Database Management', 'course': courses[0]},
            {'subject_name': 'Web Development', 'course': courses[1]},
            {'subject_name': 'Network Security', 'course': courses[1]},
            {'subject_name': 'Digital Electronics', 'course': courses[2]},
            {'subject_name': 'Microprocessors', 'course': courses[2]},
            {'subject_name': 'Thermodynamics', 'course': courses[3]},
            {'subject_name': 'Machine Design', 'course': courses[3]},
            {'subject_name': 'Structural Analysis', 'course': courses[4]},
            {'subject_name': 'Construction Management', 'course': courses[4]},
        ]
        
        advisor_users = CustomUser.objects.filter(user_type=2)
        for subject_data in subjects_data:
            try:
                # Assign random advisor to subject
                random_advisor = random.choice(advisor_users)
                subject = Subjects.objects.create(
                    subject_name=subject_data['subject_name'],
                    course_id=subject_data['course'],
                    advisor_id=random_advisor
                )
                self.stdout.write(f'Created subject: {subject.subject_name}')
            except Exception as e:
                self.stdout.write(f'Subject {subject_data["subject_name"]} already exists or error: {e}')
        
        # Create demo students
        session_year = SessionYearModel.objects.first()
        student_data = [
            {'username': 'alice.brown', 'email': 'alice.brown@student.edu', 'first_name': 'Alice', 'last_name': 'Brown', 'course': courses[0]},
            {'username': 'bob.davis', 'email': 'bob.davis@student.edu', 'first_name': 'Bob', 'last_name': 'Davis', 'course': courses[0]},
            {'username': 'carol.white', 'email': 'carol.white@student.edu', 'first_name': 'Carol', 'last_name': 'White', 'course': courses[1]},
            {'username': 'david.miller', 'email': 'david.miller@student.edu', 'first_name': 'David', 'last_name': 'Miller', 'course': courses[1]},
            {'username': 'emma.garcia', 'email': 'emma.garcia@student.edu', 'first_name': 'Emma', 'last_name': 'Garcia', 'course': courses[2]},
            {'username': 'frank.lopez', 'email': 'frank.lopez@student.edu', 'first_name': 'Frank', 'last_name': 'Lopez', 'course': courses[2]},
            {'username': 'grace.martinez', 'email': 'grace.martinez@student.edu', 'first_name': 'Grace', 'last_name': 'Martinez', 'course': courses[3]},
            {'username': 'henry.anderson', 'email': 'henry.anderson@student.edu', 'first_name': 'Henry', 'last_name': 'Anderson', 'course': courses[3]},
        ]
        
        for student_info in student_data:
            try:
                user = CustomUser.objects.create(
                    username=student_info['username'],
                    email=student_info['email'],
                    first_name=student_info['first_name'],
                    last_name=student_info['last_name'],
                    user_type=3,  # Student
                    password=make_password('password123')
                )
                
                student = Students.objects.create(
                    technical=user,
                    course_id=student_info['course'],
                    address=f"456 {student_info['first_name']} Avenue, City",
                    session_year_id=session_year,
                    gender='Male' if student_info['first_name'] in ['Bob', 'David', 'Frank', 'Henry'] else 'Female'
                )
                self.stdout.write(f'Created student: {user.first_name} {user.last_name}')
            except Exception as e:
                self.stdout.write(f'Student {student_info["username"]} already exists or error: {e}')
        
        # Create demo results
        students = Students.objects.all()
        subjects = Subjects.objects.all()
        
        for student in students:
            # Get subjects for student's course
            student_subjects = subjects.filter(course_id=student.course_id)
            for subject in student_subjects:
                try:
                    assignment_marks = random.randint(60, 95)
                    exam_marks = random.randint(45, 98)
                    
                    result = StudentResult.objects.create(
                        student_id=student,
                        subject_id=subject,
                        subject_assignment_marks=assignment_marks,
                        subject_exam_marks=exam_marks,
                        subject_assignment_total_marks=100,
                        subject_exam_total_marks=100
                    )
                    self.stdout.write(f'Created result for {student.technical.first_name} in {subject.subject_name}')
                except Exception as e:
                    pass  # Result might already exist
        
        # Create demo holidays
        holidays_data = [
            {'name': 'New Year', 'date': '2024-01-01', 'description': 'New Year Holiday'},
            {'name': 'Independence Day', 'date': '2024-08-15', 'description': 'Independence Day Celebration'},
            {'name': 'Gandhi Jayanti', 'date': '2024-10-02', 'description': 'Gandhi Jayanti Holiday'},
            {'name': 'Christmas', 'date': '2024-12-25', 'end_date': '2024-12-26', 'description': 'Christmas Holiday'},
            {'name': 'Diwali', 'date': '2024-11-12', 'end_date': '2024-11-14', 'description': 'Diwali Festival'},
        ]
        
        for holiday_data in holidays_data:
            try:
                holiday = Holiday.objects.create(
                    name=holiday_data['name'],
                    date=holiday_data['date'],
                    end_date=holiday_data.get('end_date'),
                    description=holiday_data['description'],
                    is_active=True
                )
                self.stdout.write(f'Created holiday: {holiday.name}')
            except Exception as e:
                pass  # Holiday might already exist
        
        self.stdout.write(self.style.SUCCESS('Demo data creation completed!'))
        self.stdout.write(self.style.WARNING('Default passwords for all users: password123'))
        self.stdout.write(self.style.WARNING('Please change passwords in production!'))
