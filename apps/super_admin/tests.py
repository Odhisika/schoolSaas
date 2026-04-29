from datetime import timedelta

from django.core import mail
from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from apps.accounts.models import User
from apps.super_admin.models import SubscriptionRenewal, SystemConfiguration
from apps.tenants.models import Tenant


class SuperAdminViewsTestCase(TestCase):
    def setUp(self):
        self.super_admin = User.objects.create_user(
            email='superadmin@example.com',
            password='password123',
            role=User.SUPER_ADMIN,
            is_super_admin=True,
            is_staff=True,
        )
        self.school = Tenant.objects.create(
            name='Alpha Academy',
            school_type='combined',
            email='alpha@example.com',
            phone='0240000000',
            address='Accra',
            status='active',
            subscription_plan='basic',
            subscription_end=timezone.now() + timedelta(days=10),
        )
        self.school_admin = User.objects.create_user(
            email='alpha-admin@example.com',
            password='password123',
            first_name='Alpha',
            last_name='Admin',
            role=User.SCHOOL_ADMIN,
            school=self.school,
        )
        self.client.force_login(self.super_admin)

    def test_school_edit_updates_real_school_record(self):
        response = self.client.post(
            reverse('super_admin:school_edit', args=[self.school.id]),
            {
                'name': 'Alpha Academy Updated',
                'school_type': 'primary',
                'email': 'updated@example.com',
                'phone': '0201111111',
                'address': 'Kumasi',
                'region': 'Ashanti',
                'motto': 'Knowledge First',
                'subscription_plan': 'premium',
                'status': 'active',
                'subscription_end': (timezone.now() + timedelta(days=20)).strftime('%Y-%m-%dT%H:%M'),
                'max_students': 350,
                'max_teachers': 35,
                'academic_year': '2026/2027',
                'current_term': 'second_term',
                'grading_system': 'shs',
                'allow_sms': 'on',
                'allow_mobile_money': 'on',
            },
        )

        self.assertRedirects(response, reverse('super_admin:schools'))
        self.school.refresh_from_db()
        self.assertEqual(self.school.name, 'Alpha Academy Updated')
        self.assertEqual(self.school.email, 'updated@example.com')
        self.assertEqual(self.school.max_students, 350)
        self.assertTrue(self.school.allow_mobile_money)

    def test_school_create_creates_tenant_and_admin(self):
        response = self.client.post(
            reverse('super_admin:school_create'),
            {
                'school_name': 'Gamma School',
                'school_type': 'jhs',
                'school_email': 'gamma@example.com',
                'school_phone': '0202222222',
                'school_address': 'Tema',
                'subscription_plan': 'premium',
                'admin_first_name': 'Gamma',
                'admin_last_name': 'Manager',
                'admin_email': 'gamma-admin@example.com',
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertTrue(Tenant.objects.filter(name='Gamma School').exists())
        self.assertTrue(User.objects.filter(email='gamma-admin@example.com', role=User.SCHOOL_ADMIN).exists())

    def test_school_status_update_suspends_school(self):
        response = self.client.post(
            reverse('super_admin:school_status_update', args=[self.school.id]),
            {'action': 'suspend'},
        )

        self.assertRedirects(response, reverse('super_admin:schools'))
        self.school.refresh_from_db()
        self.assertEqual(self.school.status, 'suspended')

    def test_school_manual_renewal_reactivates_expired_subscription(self):
        self.school.subscription_end = timezone.now() - timedelta(days=60)
        self.school.status = 'expired'
        self.school.save()

        response = self.client.post(
            reverse('super_admin:school_renew', args=[self.school.id]),
            {
                'plan': 'premium',
                'duration_days': 30,
                'amount_paid': '500.00',
                'payment_method': 'cash',
                'payment_reference': 'CASH-APR-2026',
                'notes': 'Paid directly to super admin in cash.',
            },
        )

        self.assertRedirects(response, reverse('super_admin:school_edit', args=[self.school.id]))
        self.school.refresh_from_db()
        self.assertEqual(self.school.subscription_plan, 'premium')
        self.assertEqual(self.school.status, 'active')
        self.assertGreater(self.school.subscription_end, timezone.now())
        renewal = SubscriptionRenewal.objects.get(school=self.school)
        self.assertEqual(renewal.payment_method, 'cash')
        self.assertEqual(renewal.plan, 'premium')

    def test_school_delete_removes_school(self):
        response = self.client.post(reverse('super_admin:school_delete', args=[self.school.id]))

        self.assertRedirects(response, reverse('super_admin:schools'))
        self.assertFalse(Tenant.objects.filter(id=self.school.id).exists())

    @override_settings(EMAIL_BACKEND='django.core.mail.backends.locmem.EmailBackend')
    def test_school_notify_sends_email(self):
        response = self.client.post(
            reverse('super_admin:school_notify', args=[self.school.id]),
            {'next': reverse('super_admin:dashboard')},
        )

        self.assertRedirects(response, reverse('super_admin:dashboard'))
        self.assertEqual(len(mail.outbox), 1)
        self.assertIn('Alpha Academy', mail.outbox[0].subject)
        self.assertIn(self.school.email, mail.outbox[0].to)

    def test_analytics_export_returns_csv(self):
        response = self.client.get(reverse('super_admin:analytics_export'))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response['Content-Type'], 'text/csv')
        self.assertIn('Total Schools', response.content.decode())

    def test_settings_save_updates_system_configuration(self):
        response = self.client.post(
            reverse('super_admin:settings'),
            {
                'section': 'general',
                'app_name': 'New Platform Name',
                'system_timezone': 'Africa/Accra',
                'support_email': 'support@newplatform.com',
                'default_from_email': 'noreply@newplatform.com',
                'sms_sender_id': 'NewSMS',
                'allow_school_registrations': 'on',
                'maintenance_message': 'Maintenance message',
                'backup_retention_days': 15,
                'storage_limit_mb': 2048,
            },
        )

        self.assertRedirects(response, f"{reverse('super_admin:settings')}?section=general")
        config = SystemConfiguration.get_solo()
        self.assertEqual(config.app_name, 'New Platform Name')
        self.assertEqual(config.support_email, 'support@newplatform.com')


class MaintenanceModeMiddlewareTestCase(TestCase):
    def setUp(self):
        self.school = Tenant.objects.create(
            name='Beta Academy',
            school_type='combined',
            email='beta@example.com',
            phone='0240000001',
            address='Accra',
            status='active',
            subscription_plan='basic',
            subscription_end=timezone.now() + timedelta(days=10),
        )
        self.user = User.objects.create_user(
            email='beta-admin@example.com',
            password='password123',
            role=User.SCHOOL_ADMIN,
            school=self.school,
        )
        config = SystemConfiguration.get_solo()
        config.maintenance_mode = True
        config.save()

    def test_maintenance_mode_blocks_non_super_admin_users(self):
        self.client.force_login(self.user)
        response = self.client.get('/')

        self.assertEqual(response.status_code, 503)
        self.assertContains(response, 'Maintenance in Progress', status_code=503)
