"""
Management command to seed the database with test data
Run: python manage.py seed_data
"""
from django.core.management.base import BaseCommand
from django.utils import timezone
from apps.tenants.models import Tenant
from apps.accounts.models import User
from apps.teachers.models import Teacher
from apps.students.models import Student
from apps.classes.models import SchoolDivision, GradeLevel, Class
from apps.subjects.models import Subject, CurriculumSubjectOffering
from apps.fees.models import FeeStructure
from datetime import date, datetime


class Command(BaseCommand):
    help = 'Seed database with test data for Ghana School SaaS'
    
    def handle(self, *args, **options):
        self.stdout.write('Seeding database with test data...\n')
        
        # 1. Create School
        self.stdout.write('1. Creating school...')
        school, created = Tenant.objects.get_or_create(
            code='SCH954251',
            defaults={
                'name': 'Lig School Group',
                'school_type': 'combined',
                'academic_year': '2025/2026',
                'current_term': 'first_term',
                'motto': 'Striving for Excellence',
                'status': 'active',
            }
        )
        if created:
            self.stdout.write(self.style.SUCCESS('   School created!'))
        else:
            self.stdout.write(self.style.WARNING('   School already exists.'))
        
        # 2. Create Users
        self.stdout.write('\n2. Creating users...')
        
        # Super admin
        if not User.objects.filter(email='admin@school.com').exists():
            User.objects.create_superuser(
                email='admin@school.com',
                password='admin123',
                first_name='Super',
                last_name='Admin'
            )
            self.stdout.write(self.style.SUCCESS('   Super admin created: admin@school.com / admin123'))
        else:
            self.stdout.write(self.style.WARNING('   Super admin already exists.'))
        
        # School admin
        if not User.objects.filter(email='principal@school.com').exists():
            User.objects.create_user(
                email='principal@school.com',
                password='admin123',
                first_name='School',
                last_name='Admin',
                role='school_admin',
                school=school
            )
            self.stdout.write(self.style.SUCCESS('   School admin created: principal@school.com / admin123'))
        
        # Teacher user
        teacher_user, teacher_created = User.objects.get_or_create(
            email='ezekiellamptey@gmail.com',
            defaults={
                'first_name': 'Ezekiel',
                'last_name': 'Lamptey',
                'role': 'teacher',
                'school': school,
            }
        )
        if teacher_created:
            teacher_user.set_password('teacher123')
            teacher_user.save()
            self.stdout.write(self.style.SUCCESS('   Teacher user created: ezekiellamptey@gmail.com / teacher123'))
        else:
            self.stdout.write(self.style.WARNING('   Teacher user already exists.'))
        
        # Accountant user
        if not User.objects.filter(email='accountant@school.com').exists():
            User.objects.create_user(
                email='accountant@school.com',
                password='account123',
                first_name='Account',
                last_name='Officer',
                role='account',
                school=school
            )
            self.stdout.write(self.style.SUCCESS('   Accountant created: accountant@school.com / account123'))
        
        # Parent user
        if not User.objects.filter(email='parent@school.com').exists():
            User.objects.create_user(
                email='parent@school.com',
                password='parent123',
                first_name='John',
                last_name='Doe',
                role='parent',
                school=school
            )
            self.stdout.write(self.style.SUCCESS('   Parent created: parent@school.com / parent123'))
        
        # 3. Create Divisions
        self.stdout.write('\n3. Creating divisions and grade levels...')
        
        division_configs = [
            {'division_type': 'kindergarten', 'name': 'Kindergarten', 'code': 'KG', 'sort_order': 20},
            {'division_type': 'primary', 'name': 'Primary', 'code': 'PRIMARY', 'sort_order': 30},
            {'division_type': 'jhs', 'name': 'JHS', 'code': 'JHS', 'sort_order': 40},
        ]
        
        divisions = {}
        for config in division_configs:
            div, created = SchoolDivision.objects.get_or_create(
                school=school,
                code=config['code'],
                defaults=config
            )
            divisions[config['division_type']] = div
            if created:
                self.stdout.write(f'   Created division: {div.name}')
        
        # Create Grade Levels
        grade_configs = [
            # KG
            {'division': divisions['kindergarten'], 'name': 'KG 1', 'short_name': 'KG1', 'level_code': 'KG1', 'numeric_order': 1, 'key_phase': 'foundation'},
            {'division': divisions['kindergarten'], 'name': 'KG 2', 'short_name': 'KG2', 'level_code': 'KG2', 'numeric_order': 2, 'key_phase': 'foundation'},
            # Primary
            {'division': divisions['primary'], 'name': 'Primary 1', 'short_name': 'P1', 'level_code': 'P1', 'numeric_order': 1, 'key_phase': 'lower_primary', 'official_basic_code': 'B1'},
            {'division': divisions['primary'], 'name': 'Primary 2', 'short_name': 'P2', 'level_code': 'P2', 'numeric_order': 2, 'key_phase': 'lower_primary', 'official_basic_code': 'B2'},
            {'division': divisions['primary'], 'name': 'Primary 3', 'short_name': 'P3', 'level_code': 'P3', 'numeric_order': 3, 'key_phase': 'lower_primary', 'official_basic_code': 'B3'},
            {'division': divisions['primary'], 'name': 'Primary 4', 'short_name': 'P4', 'level_code': 'P4', 'numeric_order': 4, 'key_phase': 'upper_primary', 'official_basic_code': 'B4'},
            {'division': divisions['primary'], 'name': 'Primary 5', 'short_name': 'P5', 'level_code': 'P5', 'numeric_order': 5, 'key_phase': 'upper_primary', 'official_basic_code': 'B5'},
            {'division': divisions['primary'], 'name': 'Primary 6', 'short_name': 'P6', 'level_code': 'P6', 'numeric_order': 6, 'key_phase': 'upper_primary', 'official_basic_code': 'B6'},
            # JHS
            {'division': divisions['jhs'], 'name': 'JHS 1', 'short_name': 'JHS1', 'level_code': 'JHS1', 'numeric_order': 1, 'key_phase': 'jhs'},
            {'division': divisions['jhs'], 'name': 'JHS 2', 'short_name': 'JHS2', 'level_code': 'JHS2', 'numeric_order': 2, 'key_phase': 'jhs'},
            {'division': divisions['jhs'], 'name': 'JHS 3', 'short_name': 'JHS3', 'level_code': 'JHS3', 'numeric_order': 3, 'key_phase': 'jhs'},
        ]
        
        grade_levels = {}
        for config in grade_configs:
            gl, created = GradeLevel.objects.get_or_create(
                school=school,
                level_code=config['level_code'],
                defaults=config
            )
            grade_levels[config['level_code']] = gl
            if created:
                self.stdout.write(f'   Created grade level: {gl.name}')
        
        # 4. Create Classes
        self.stdout.write('\n4. Creating classes...')
        classes_created = 0
        class_configs = [
            ('KG1', ['A', 'B']),
            ('KG2', ['A', 'B']),
            ('P1', ['A', 'B']),
            ('P2', ['A', 'B']),
            ('P3', ['A', 'B']),
            ('P4', ['A', 'B']),
            ('P5', ['A', 'B']),
            ('P6', ['A', 'B']),
            ('JHS1', ['A', 'B']),
            ('JHS2', ['A', 'B']),
            ('JHS3', ['A', 'B']),
        ]
        
        for level_code, streams in class_configs:
            grade_level = grade_levels[level_code]
            for stream in streams:
                cls, created = Class.objects.get_or_create(
                    school=school,
                    grade_level=grade_level,
                    stream_code=stream,
                    defaults={'is_active': True}
                )
                if created:
                    classes_created += 1
        
        self.stdout.write(self.style.SUCCESS(f'   Created {classes_created} classes!'))
        
        # 5. Create Subjects
        self.stdout.write('\n5. Creating subjects...')
        subject_defaults = [
            {'code': 'LNL', 'name': 'Language and Literacy', 'is_core': True},
            {'code': 'NUM', 'name': 'Numeracy', 'is_core': True},
            {'code': 'KGCA', 'name': 'Creative Arts', 'is_core': True},
            {'code': 'KGOWOP', 'name': 'Our World Our People', 'is_core': True},
            {'code': 'ENG', 'name': 'English Language', 'is_core': True},
            {'code': 'MATH', 'name': 'Mathematics', 'is_core': True},
            {'code': 'SCI', 'name': 'Science', 'is_core': True},
            {'code': 'HIST', 'name': 'History', 'is_core': True},
            {'code': 'CA', 'name': 'Creative Arts', 'is_core': True},
            {'code': 'OWOP', 'name': 'Our World Our People', 'is_core': True},
            {'code': 'RME', 'name': 'Religious and Moral Education', 'is_core': True},
            {'code': 'PE', 'name': 'Physical Education', 'is_core': True},
            {'code': 'GHL', 'name': 'Ghanaian Language', 'is_core': True},
            {'code': 'COMP', 'name': 'Computing', 'is_core': True},
            {'code': 'FR', 'name': 'French', 'is_core': False},
            {'code': 'SST', 'name': 'Social Studies', 'is_core': True},
            {'code': 'CAD', 'name': 'Creative Arts and Design', 'is_core': True},
            {'code': 'CT', 'name': 'Career Technology', 'is_core': True},
            {'code': 'PHE', 'name': 'Physical and Health Education', 'is_core': True},
        ]
        
        subjects = {}
        for sdata in subject_defaults:
            subject, created = Subject.objects.get_or_create(
                school=school,
                code=sdata['code'],
                defaults={**sdata, 'is_active': True}
            )
            subjects[sdata['code']] = subject
            if created:
                self.stdout.write(f'   Created subject: {subject.name}')
        
        # 6. Create Curriculum Offerings
        self.stdout.write('\n6. Creating curriculum offerings...')
        offerings_created = 0
        offering_map = {
            'KG1': ['LNL', 'NUM', 'KGCA', 'KGOWOP'],
            'KG2': ['LNL', 'NUM', 'KGCA', 'KGOWOP'],
            'P1': ['ENG', 'MATH', 'SCI', 'HIST', 'CA', 'OWOP', 'RME', 'PE', 'GHL'],
            'P2': ['ENG', 'MATH', 'SCI', 'HIST', 'CA', 'OWOP', 'RME', 'PE', 'GHL'],
            'P3': ['ENG', 'MATH', 'SCI', 'HIST', 'CA', 'OWOP', 'RME', 'PE', 'GHL'],
            'P4': ['ENG', 'MATH', 'SCI', 'HIST', 'CA', 'OWOP', 'RME', 'PE', 'GHL', 'COMP', 'FR'],
            'P5': ['ENG', 'MATH', 'SCI', 'HIST', 'CA', 'OWOP', 'RME', 'PE', 'GHL', 'COMP', 'FR'],
            'P6': ['ENG', 'MATH', 'SCI', 'HIST', 'CA', 'OWOP', 'RME', 'PE', 'GHL', 'COMP', 'FR'],
            'JHS1': ['ENG', 'MATH', 'SCI', 'SST', 'GHL', 'RME', 'CAD', 'CT', 'COMP', 'PHE', 'FR'],
            'JHS2': ['ENG', 'MATH', 'SCI', 'SST', 'GHL', 'RME', 'CAD', 'CT', 'COMP', 'PHE', 'FR'],
            'JHS3': ['ENG', 'MATH', 'SCI', 'SST', 'GHL', 'RME', 'CAD', 'CT', 'COMP', 'PHE', 'FR'],
        }
        
        for level_code, subject_codes in offering_map.items():
            grade_level = grade_levels[level_code]
            division = grade_level.division
            for code in subject_codes:
                subject = subjects[code]
                offering, created = CurriculumSubjectOffering.objects.get_or_create(
                    school=school,
                    division=division,
                    grade_level=grade_level,
                    subject=subject,
                    academic_year=school.academic_year,
                    defaults={'is_core': subject.is_core, 'is_optional': not subject.is_core}
                )
                if created:
                    offerings_created += 1
        
        self.stdout.write(self.style.SUCCESS(f'   Created {offerings_created} curriculum offerings!'))
        
        # 7. Create Teacher Profile
        self.stdout.write('\n7. Creating teacher profile...')
        if not Teacher.objects.filter(email='ezekiellamptey@gmail.com').exists():
            Teacher.objects.create(
                user=teacher_user,
                school=school,
                staff_id='SCH954251/TCH/2026/001',
                first_name='Ezekiel',
                last_name='Lamptey',
                date_of_birth=date(1990, 1, 1),
                gender='male',
                phone='1234567890',
                email='ezekiellamptey@gmail.com',
                specialization='Mathematics',
                division=divisions['primary'],
                date_joined=date(2024, 9, 1),
            )
            self.stdout.write(self.style.SUCCESS('   Teacher profile created with Primary division!'))
        else:
            self.stdout.write(self.style.WARNING('   Teacher profile already exists.'))
        
        # 8. Create Test Students
        self.stdout.write('\n8. Creating test students...')
        students_created = 0
        p5_grade = grade_levels['P5']
        p5a_class = Class.objects.get(school=school, grade_level=p5_grade, stream_code='A')
        
        for i in range(1, 6):
            student, created = Student.objects.get_or_create(
                school=school,
                first_name=f'Student',
                last_name=f'Test{i}',
                defaults={
                    'date_of_birth': date(2014, 1, i),
                    'gender': 'male' if i % 2 == 0 else 'female',
                    'current_class': p5a_class,
                    'status': 'active',
                    'parent_name': f'Parent Test{i}',
                    'parent_phone': f'050000000{i}',
                    'parent_email': f'parent{i}@school.com',
                }
            )
            if created:
                students_created += 1
        
        self.stdout.write(self.style.SUCCESS(f'   Created {students_created} test students in P5A!'))
        
        # 9. Create Fee Structure
        self.stdout.write('\n9. Creating fee structure...')
        if not FeeStructure.objects.filter(school=school).exists():
            FeeStructure.objects.create(
                school=school,
                name='Standard Tuition - Primary 5',
                class_assigned=p5a_class,
                academic_year=school.academic_year,
                term='first_term',
                amount=500.00,
                is_active=True,
            )
            self.stdout.write(self.style.SUCCESS('   Fee structure created!'))
        else:
            self.stdout.write(self.style.WARNING('   Fee structure already exists.'))
        
        self.stdout.write(self.style.SUCCESS('\n\n=== SEED DATA COMPLETE! ==='))
        self.stdout.write('')
        self.stdout.write('Login Credentials:')
        self.stdout.write('  Super Admin: admin@school.com / admin123')
        self.stdout.write('  School Admin: principal@school.com / admin123')
        self.stdout.write('  Teacher: ezekiellamptey@gmail.com / teacher123')
        self.stdout.write('  Accountant: accountant@school.com / account123')
        self.stdout.write('  Parent: parent@school.com / parent123')
        self.stdout.write('')
        self.stdout.write(f'School Code: {school.code}')
        self.stdout.write(f'Visit: http://localhost:8000/{school.code}/')
