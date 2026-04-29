"""
Management command to set up initial timetable data for Ghana schools
"""
from django.core.management.base import BaseCommand
from django.utils import timezone
from apps.timetable.models import TimeSlot, TimetableTemplate, TimetableTemplateEntry
from apps.tenants.models import Tenant
from apps.subjects.models import Subject
from apps.classes.models import SchoolDivision
from datetime import datetime


class Command(BaseCommand):
    help = 'Create initial timetable data (time slots and templates) for Ghana schools'
    
    def handle(self, *args, **options):
        # Get first school
        school = Tenant.objects.first()
        if not school:
            self.stdout.write(self.style.ERROR('No school found. Create a school first.'))
            return
        
        self.stdout.write(f'Setting up timetable data for {school.name}...')
        
        # Create time slots (Ghana school day: 8am-1pm, 7 periods)
        timeslots_data = [
            (1, 1, '08:00', '08:40'),
            (1, 2, '08:40', '09:20'),
            (1, 3, '09:20', '10:00'),
            (1, 4, '10:20', '11:00'),
            (1, 5, '11:00', '11:40'),
            (1, 6, '11:40', '12:20'),
            (1, 7, '12:20', '13:00'),
            (2, 1, '08:00', '08:40'),
            (2, 2, '08:40', '09:20'),
            (2, 3, '09:20', '10:00'),
            (2, 4, '10:20', '11:00'),
            (2, 5, '11:00', '11:40'),
            (2, 6, '11:40', '12:20'),
            (2, 7, '12:20', '13:00'),
            (3, 1, '08:00', '08:40'),
            (3, 2, '08:40', '09:20'),
            (3, 3, '09:20', '10:00'),
            (3, 4, '10:20', '11:00'),
            (3, 5, '11:00', '11:40'),
            (3, 6, '11:40', '12:20'),
            (3, 7, '12:20', '13:00'),
            (4, 1, '08:00', '08:40'),
            (4, 2, '08:40', '09:20'),
            (4, 3, '09:20', '10:00'),
            (4, 4, '10:20', '11:00'),
            (4, 5, '11:00', '11:40'),
            (4, 6, '11:40', '12:20'),
            (4, 7, '12:20', '13:00'),
            (5, 1, '08:00', '08:40'),
            (5, 2, '08:40', '09:20'),
            (5, 3, '09:20', '10:00'),
            (5, 4, '10:20', '11:00'),
            (5, 5, '11:00', '11:40'),
            (5, 6, '11:40', '12:20'),
            (5, 7, '12:20', '13:00'),
        ]
        
        for day, period, start, end in timeslots_data:
            slot, created = TimeSlot.objects.get_or_create(
                school=school,
                day=day,
                period_number=period,
                defaults={
                    'start_time': datetime.strptime(start, '%H:%M').time(),
                    'end_time': datetime.strptime(end, '%H:%M').time(),
                }
            )
            if created:
                self.stdout.write(f'  Created time slot: {slot}')
        
        self.stdout.write(self.style.SUCCESS('Time slots created!'))
        
        # Create templates for each division
        try:
            primary_div = SchoolDivision.objects.get(school=school, division_type='primary')
            jhs_div = SchoolDivision.objects.get(school=school, division_type='jhs')
            
            # Primary Template
            template, created = TimetableTemplate.objects.get_or_create(
                school=school,
                name='Primary Template',
                defaults={'division': primary_div, 'is_active': True, 'is_default': True}
            )
            
            if created:
                self.stdout.write('Creating Primary template entries...')
                # Primary subjects (ENG, MATH, SCI, etc.)
                # Map subjects to specific day/period slots
                primary_entries = [
                    ('ENG', 1, 1), ('ENG', 2, 1), ('ENG', 3, 1), ('ENG', 4, 1),
                    ('MATH', 1, 2), ('MATH', 2, 2), ('MATH', 3, 2), ('MATH', 4, 2),
                    ('SCI', 2, 3), ('SCI', 3, 3), ('SCI', 5, 3),
                    ('OWOP', 1, 4), ('OWOP', 5, 4),
                    ('CA', 3, 5), ('CA', 6, 5),
                    ('RME', 4, 6), ('RME', 6, 6),
                    ('GHL', 5, 7), ('GHL', 7, 7),
                    ('COMP', 2, 8), ('COMP', 7, 8),
                ]
                
                for code, day, period in primary_entries:
                    try:
                        subject = Subject.objects.get(school=school, code=code)
                        TimetableTemplateEntry.objects.get_or_create(
                            template=template,
                            subject=subject,
                            day=day,
                            period_number=period,
                            defaults={'weekly_count': 1}
                        )
                    except Subject.DoesNotExist:
                        self.stdout.write(self.style.WARNING(f'  Subject {code} not found, skipping...'))
                
                self.stdout.write(self.style.SUCCESS('  Primary template created!'))
            
            # JHS Template
            template, created = TimetableTemplate.objects.get_or_create(
                school=school,
                name='JHS Template',
                defaults={'division': jhs_div, 'is_active': True, 'is_default': True}
            )
            
            if created:
                self.stdout.write('Creating JHS template entries...')
                jhs_entries = [
                    ('ENG', 1, 1), ('ENG', 2, 1), ('ENG', 3, 1), ('ENG', 4, 1),
                    ('MATH', 1, 2), ('MATH', 2, 2), ('MATH', 3, 2), ('MATH', 4, 2),
                    ('SCI', 2, 3), ('SCI', 3, 3), ('SCI', 5, 3),
                    ('SST', 1, 4), ('SST', 5, 4), ('SST', 6, 4),
                    ('GHL', 4, 5), ('GHL', 7, 5),
                    ('CAD', 3, 6), ('CAD', 6, 6),
                    ('CT', 2, 7), ('CT', 7, 7),
                    ('COMP', 4, 8), ('COMP', 6, 8),
                    ('PHE', 5, 9), ('PHE', 7, 9),
                ]
                
                for code, day, period in jhs_entries:
                    try:
                        subject = Subject.objects.get(school=school, code=code)
                        TimetableTemplateEntry.objects.get_or_create(
                            template=template,
                            subject=subject,
                            day=day,
                            period_number=period,
                            defaults={'weekly_count': 1}
                        )
                    except Subject.DoesNotExist:
                        self.stdout.write(self.style.WARNING(f'  Subject {code} not found, skipping...'))
                
                self.stdout.write(self.style.SUCCESS('  JHS template created!'))
        
        except SchoolDivision.DoesNotExist as e:
            self.stdout.write(self.style.WARNING(f'Division not found: {e}'))
        
        self.stdout.write(self.style.SUCCESS('\nDone! Timetable data setup complete.'))
