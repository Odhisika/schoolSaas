from datetime import date, timedelta

from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from apps.accounts.models import User
from apps.attendance.models import Attendance
from apps.classes.models import Class
from apps.communications.models import Announcement
from apps.fees.models import FeeStructure, StudentPayment
from apps.grades.models import Grade
from apps.students.models import Student
from apps.subjects.models import CurriculumSubjectOffering, Subject, SubjectAssignment
from apps.teachers.models import Teacher
from apps.tenants.models import Tenant
from apps.timetable.models import TimetableEntry


class SchoolAdminPagesTestCase(TestCase):
    def setUp(self):
        self.school = Tenant.objects.create(
            name='Omega Academy',
            school_type='jhs',
            email='omega@example.com',
            phone='0241111111',
            address='Accra',
            status='active',
            subscription_plan='basic',
            subscription_end=timezone.now() + timedelta(days=30),
        )
        self.school_admin = User.objects.create_user(
            email='admin@omega.com',
            password='password123',
            role=User.SCHOOL_ADMIN,
            school=self.school,
        )
        self.teacher = Teacher.objects.create(
            school=self.school,
            staff_id=f'{self.school.code}/TCH/2026/001',
            first_name='Kwame',
            last_name='Mensah',
            date_of_birth=date(1990, 1, 1),
            gender='male',
            phone='0242222222',
            email='teacher@omega.com',
            address='Accra',
            qualifications='B.Ed',
            specialization='Mathematics',
            date_joined=date.today(),
            is_active=True,
        )
        self.classroom = Class.objects.create(
            school=self.school,
            name='JHS 1A',
            level='JHS1',
            section='A',
            class_teacher=self.teacher,
            capacity=40,
        )
        self.subject = Subject.objects.get(school=self.school, code='MATH')
        self.curriculum_offering = CurriculumSubjectOffering.objects.get(
            school=self.school,
            grade_level=self.classroom.grade_level,
            subject=self.subject,
            academic_year=self.school.academic_year,
        )
        self.subject_assignment = SubjectAssignment.objects.create(
            offering=self.curriculum_offering,
            teacher=self.teacher,
            class_assigned=self.classroom,
            academic_year=self.school.academic_year,
            term='first_term',
        )
        self.student = Student.objects.create(
            school=self.school,
            student_id=f'{self.school.code}/2026/0001',
            first_name='Ama',
            last_name='Boateng',
            date_of_birth=date(2011, 5, 1),
            gender='female',
            address='Accra',
            current_class=self.classroom,
            parent_name='Parent One',
            parent_phone='0243333333',
            emergency_contact_name='Parent One',
            emergency_contact_phone='0243333333',
            emergency_contact_relationship='Mother',
            status='active',
        )
        Attendance.objects.create(
            school=self.school,
            student=self.student,
            class_attended=self.classroom,
            date=timezone.now().date(),
            status='present',
            marked_by=self.teacher,
        )
        Grade.objects.create(
            school=self.school,
            student=self.student,
            subject=self.subject,
            class_assigned=self.classroom,
            academic_year=self.school.academic_year,
            term='first_term',
            class_score=35,
            exam_score=55,
        )
        self.client.force_login(self.school_admin)

    def test_attendance_report_page_renders(self):
        response = self.client.get(
            reverse('attendance:report', kwargs={'school_code': self.school.code}),
            {
                'class_id': self.classroom.id,
                'start_date': timezone.now().date().strftime('%Y-%m-%d'),
                'end_date': timezone.now().date().strftime('%Y-%m-%d'),
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Attendance Reports')
        self.assertContains(response, self.student.get_full_name())

    def test_grade_overview_page_renders(self):
        response = self.client.get(
            reverse('grades:overview', kwargs={'school_code': self.school.code}),
            {
                'class_id': self.classroom.id,
                'term': 'first_term',
                'year': self.school.academic_year,
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Grade Overview')
        self.assertContains(response, self.subject.name)

    def test_fees_page_can_create_structure_and_payment(self):
        response = self.client.post(
            reverse('fees:index', kwargs={'school_code': self.school.code}),
            {
                'action': 'create_structure',
                'name': 'Term Fees',
                'class_assigned': self.classroom.id,
                'academic_year': self.school.academic_year,
                'term': 'first_term',
                'amount': '500.00',
                'due_date': timezone.now().date().strftime('%Y-%m-%d'),
                'description': 'Core term fees',
                'is_active': 'on',
            },
        )
        self.assertRedirects(response, reverse('fees:index', kwargs={'school_code': self.school.code}))
        structure = FeeStructure.objects.get(name='Term Fees')

        response = self.client.post(
            reverse('fees:index', kwargs={'school_code': self.school.code}),
            {
                'action': 'record_payment',
                'student': self.student.id,
                'fee_structure': structure.id,
                'amount_paid': '200.00',
                'payment_date': timezone.now().date().strftime('%Y-%m-%d'),
                'payment_method': 'cash',
                'reference': 'REC-001',
                'notes': 'Paid in cash',
            },
        )
        self.assertRedirects(response, reverse('fees:index', kwargs={'school_code': self.school.code}))
        self.assertEqual(StudentPayment.objects.filter(student=self.student).count(), 1)

    def test_communications_page_can_create_announcement(self):
        response = self.client.post(
            reverse('communications:index', kwargs={'school_code': self.school.code}),
            {
                'title': 'PTA Meeting',
                'message': 'PTA meeting this Friday.',
                'audience': 'all_users',
                'delivery_channel': 'in_app',
                'is_published': 'on',
            },
        )

        self.assertRedirects(response, reverse('communications:index', kwargs={'school_code': self.school.code}))
        self.assertTrue(Announcement.objects.filter(title='PTA Meeting', school=self.school).exists())

    def test_timetable_page_can_create_entry(self):
        response = self.client.post(
            reverse('timetable:index', kwargs={'school_code': self.school.code}),
            {
                'class_assigned': self.classroom.id,
                'offering': self.curriculum_offering.id,
                'teacher': self.teacher.id,
                'day_of_week': 'monday',
                'start_time': '08:00',
                'end_time': '09:00',
                'room': 'R1',
            },
        )

        self.assertRedirects(
            response,
            f"{reverse('timetable:index', kwargs={'school_code': self.school.code})}?class_id={self.classroom.id}",
        )
        self.assertTrue(
            TimetableEntry.objects.filter(
                class_assigned=self.classroom,
                offering=self.curriculum_offering,
                teacher=self.teacher,
            ).exists()
        )

    def test_subjects_page_renders_curriculum_offerings(self):
        response = self.client.get(reverse('subjects:list', kwargs={'school_code': self.school.code}))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Subjects & Curriculum')
        self.assertContains(response, self.curriculum_offering.grade_level.name)
        self.assertContains(response, self.curriculum_offering.subject.name)
        self.assertContains(response, self.teacher.get_full_name())

    def test_teacher_detail_shows_subject_assignments(self):
        response = self.client.get(
            reverse('teachers:detail', kwargs={'school_code': self.school.code, 'teacher_id': self.teacher.id})
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Subject Assignments')
        self.assertContains(response, self.curriculum_offering.subject.name)

    def test_school_settings_page_updates_branding_and_grading(self):
        response = self.client.post(
            reverse('dashboard:settings', kwargs={'school_code': self.school.code}),
            {
                'motto': 'Knowledge with Character',
                'mission_statement': 'Develop disciplined learners.',
                'vision_statement': 'Become the leading digital school in Accra.',
                'primary_color': '#123456',
                'secondary_color': '#654321',
                'exam_score_enabled': 'on',
                'exam_score_weight': '60',
                'assignment_score_enabled': 'on',
                'assignment_score_weight': '10',
                'quiz_score_enabled': 'on',
                'quiz_score_weight': '10',
                'project_score_enabled': 'on',
                'project_score_weight': '10',
                'other_score_enabled': 'on',
                'other_score_weight': '10',
                'class_score_weight': '0',
                'pass_mark': '50',
                'grade_a1_min': '80',
                'grade_b2_min': '70',
                'grade_b3_min': '65',
                'grade_c4_min': '60',
                'grade_c5_min': '55',
                'grade_c6_min': '50',
                'grade_d7_min': '45',
                'grade_e8_min': '40',
            },
        )

        self.assertRedirects(response, reverse('dashboard:settings', kwargs={'school_code': self.school.code}))
        self.school.refresh_from_db()
        self.assertEqual(self.school.motto, 'Knowledge with Character')
        self.assertEqual(self.school.primary_color, '#123456')
        self.assertFalse(self.school.class_score_enabled)
        self.assertTrue(self.school.assignment_score_enabled)
        self.assertEqual(self.school.pass_mark, 50)

    def test_grade_entry_uses_school_component_weights(self):
        self.school.class_score_enabled = False
        self.school.class_score_weight = 0
        self.school.exam_score_enabled = True
        self.school.exam_score_weight = 60
        self.school.assignment_score_enabled = True
        self.school.assignment_score_weight = 10
        self.school.quiz_score_enabled = True
        self.school.quiz_score_weight = 10
        self.school.project_score_enabled = True
        self.school.project_score_weight = 10
        self.school.other_score_enabled = True
        self.school.other_score_weight = 10
        self.school.pass_mark = 50
        self.school.save()

        response = self.client.post(
            reverse('grades:entry', kwargs={'school_code': self.school.code}),
            {
                'class_id': self.classroom.id,
                'subject_id': self.subject.id,
                'term': 'first_term',
                'year': self.school.academic_year,
                f'exam_score_{self.student.id}': '50',
                f'assignment_score_{self.student.id}': '10',
                f'quiz_score_{self.student.id}': '10',
                f'project_score_{self.student.id}': '5',
                f'other_score_{self.student.id}': '5',
                f'remarks_{self.student.id}': 'Good work',
            },
        )

        self.assertRedirects(
            response,
            f"{reverse('grades:entry', kwargs={'school_code': self.school.code})}?class_id={self.classroom.id}&subject_id={self.subject.id}&term=first_term&year={self.school.academic_year}",
        )
        grade = Grade.objects.get(student=self.student, subject=self.subject, term='first_term')
        self.assertEqual(float(grade.total_score), 80.0)
        self.assertEqual(grade.grade, 'A1')
        self.assertEqual(float(grade.class_score), 0.0)
        self.assertEqual(float(grade.exam_score), 50.0)
