"""
BiyoRaad - billing and database tests.

Written by Xamda Abdi Ali (Database & Testing) and aligned with the shared
models. Run:  python manage.py test biyoraad.billing -v 2
Test IDs (TC01...) match docs/database/03_test_cases.md.
"""
import datetime
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.db.models import ProtectedError
from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APIClient

from biyoraad.accounts.models import Profile
from biyoraad.locations.models import District, Region, Town
from biyoraad.reports.models import Report
from biyoraad.water_sources.models import WaterSource

from .models import Bill, Meter, Payment, WaterUsage

User = get_user_model()


class BaseData(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.region = Region.objects.create(name='Maroodi Jeex')
        cls.district = District.objects.create(name='Hargeisa', region=cls.region)
        cls.town = Town.objects.create(name='Hargeisa', district=cls.district)
        cls.customer = User.objects.create_user('ali', password='Pass12345')
        cls.other = User.objects.create_user('omar', password='Pass12345')
        cls.officer = User.objects.create_user('tech1', password='Pass12345')
        Profile.objects.create(user=cls.customer)
        Profile.objects.create(user=cls.other)
        Profile.objects.create(user=cls.officer, role='water_officer')
        cls.source = WaterSource.objects.create(
            name='Borehole A', source_type='borehole', region=cls.region,
            district=cls.district, town=cls.town,
            latitude=Decimal('9.560000'), longitude=Decimal('44.065000'),
        )
        cls.meter = Meter.objects.create(
            customer=cls.customer, water_source=cls.source,
            meter_number='MTR-001', installed_date=datetime.date(2026, 1, 1),
        )

    def make_usage(self, prev=10, cur=25, date=datetime.date(2026, 11, 1)):
        return WaterUsage.objects.create(
            meter=self.meter, reading_date=date,
            previous_reading=prev, current_reading=cur,
        )

    def make_bill(self, usage=None, due=datetime.date(2099, 12, 1)):
        usage = usage or self.make_usage()
        return Bill.objects.create(
            customer=self.customer, usage=usage,
            amount=Bill.calculate_amount(usage), due_date=due,
        )


class ProfileTests(BaseData):
    def test_TC01_profile_default_role_is_community_member(self):
        user = User.objects.create_user('new', password='Pass12345')
        self.assertEqual(Profile.objects.create(user=user).role, 'community_member')

    def test_TC02_one_profile_per_user(self):
        with self.assertRaises(IntegrityError), transaction.atomic():
            Profile.objects.create(user=self.customer)


class WaterSourceTests(BaseData):
    def test_TC03_town_in_use_cannot_be_deleted(self):
        with self.assertRaises(ProtectedError):
            self.town.delete()

    def test_TC04_default_availability_is_available(self):
        self.assertEqual(self.source.availability_status, 'available')


class MeterTests(BaseData):
    def test_TC05_meter_number_unique(self):
        with self.assertRaises(IntegrityError), transaction.atomic():
            Meter.objects.create(
                customer=self.customer, meter_number='MTR-001',
                installed_date=datetime.date(2026, 2, 1),
            )

    def test_TC06_delete_source_keeps_meter(self):
        self.source.delete()
        self.meter.refresh_from_db()
        self.assertIsNone(self.meter.water_source)

    def test_TC07_delete_customer_deletes_meters(self):
        self.customer.delete()
        self.assertEqual(Meter.objects.count(), 0)


class UsageTests(BaseData):
    def test_TC08_consumption_calculation(self):
        self.assertEqual(self.make_usage(10, 25).consumption, Decimal('15'))

    def test_TC09_current_less_than_previous_rejected(self):
        with self.assertRaises(ValidationError):
            self.make_usage(prev=50, cur=20)

    def test_TC10_negative_reading_rejected(self):
        with self.assertRaises(ValidationError):
            self.make_usage(prev=0, cur=-5)

    def test_TC11_one_reading_per_meter_per_date(self):
        self.make_usage()
        with self.assertRaises((ValidationError, IntegrityError)):
            with transaction.atomic():
                self.make_usage(prev=25, cur=30)


class BillTests(BaseData):
    def test_TC12_bill_amount_calculation(self):
        self.assertEqual(Bill.calculate_amount(self.make_usage(10, 25)), Decimal('22.50'))

    def test_TC13_new_bill_is_unpaid(self):
        self.assertEqual(self.make_bill().status, Bill.Status.UNPAID)

    def test_TC14_one_bill_per_usage(self):
        bill = self.make_bill()
        with self.assertRaises(IntegrityError), transaction.atomic():
            Bill.objects.create(
                customer=self.customer, usage=bill.usage, amount=5,
                due_date=datetime.date(2026, 12, 5),
            )

    def test_TC25_bill_customer_must_own_the_meter(self):
        bill = Bill(customer=self.other, usage=self.make_usage(),
                    amount=1, due_date=datetime.date(2099, 1, 1))
        with self.assertRaises(ValidationError):
            bill.full_clean()

    def test_TC26_past_due_unpaid_bill_becomes_overdue(self):
        bill = self.make_bill(due=datetime.date(2026, 1, 1))
        bill.refresh_status(today=datetime.date(2026, 6, 1))
        self.assertEqual(bill.status, Bill.Status.OVERDUE)


class PaymentTests(BaseData):
    def test_TC15_partial_payment_sets_partial(self):
        bill = self.make_bill()
        Payment.objects.create(bill=bill, amount=Decimal('10.00'))
        bill.refresh_from_db()
        self.assertEqual(bill.status, Bill.Status.PARTIAL)
        self.assertEqual(bill.balance, Decimal('12.50'))

    def test_TC16_full_payment_sets_paid(self):
        bill = self.make_bill()
        Payment.objects.create(bill=bill, amount=bill.amount, method='evc', reference='EVC123')
        bill.refresh_from_db()
        self.assertEqual(bill.status, Bill.Status.PAID)
        self.assertEqual(bill.balance, Decimal('0.00'))

    def test_TC17_two_payments_complete_bill(self):
        bill = self.make_bill()
        Payment.objects.create(bill=bill, amount=Decimal('12.50'))
        Payment.objects.create(bill=bill, amount=Decimal('10.00'))
        bill.refresh_from_db()
        self.assertEqual(bill.status, Bill.Status.PAID)

    def test_TC18_zero_payment_rejected(self):
        with self.assertRaises(ValidationError):
            Payment.objects.create(bill=self.make_bill(), amount=Decimal('0'))

    def test_TC23_overpayment_rejected(self):
        bill = self.make_bill()
        with self.assertRaises(ValidationError):
            Payment.objects.create(bill=bill, amount=Decimal('30.00'))
        self.assertEqual(bill.payments.count(), 0)

    def test_TC24_non_cash_payment_needs_reference(self):
        with self.assertRaises(ValidationError):
            Payment.objects.create(bill=self.make_bill(), amount=Decimal('5'), method='evc')


class ReportAsComplaintTests(BaseData):
    """Complaints are community reports (reports app), not a second table."""

    def test_TC19_new_report_is_pending(self):
        report = Report.objects.create(
            title='Leak', description='Pipe leaking', report_type='other',
            location=self.town, submitted_by=self.customer,
        )
        self.assertEqual(report.status, 'pending')

    def test_TC20_officer_can_move_report_to_under_review(self):
        report = Report.objects.create(
            title='No water', description='Dry', report_type='water_shortage',
            location=self.town, submitted_by=self.customer,
        )
        client = APIClient()
        client.force_authenticate(self.officer)
        response = client.patch(
            f'/api/reports/{report.id}/', {'status': 'under_review'}, format='json',
        )
        self.assertEqual(response.status_code, 200)
        report.refresh_from_db()
        self.assertEqual(report.status, 'under_review')


class AuthenticationTests(BaseData):
    def test_TC21_login_valid_credentials(self):
        self.assertTrue(self.client.login(username='ali', password='Pass12345'))

    def test_TC22_login_wrong_password(self):
        self.assertFalse(self.client.login(username='ali', password='wrong'))


class BillingApiTests(BaseData):
    def api(self, user=None):
        client = APIClient()
        if user:
            client.force_authenticate(user)
        return client

    def test_TC27_anonymous_cannot_read_billing(self):
        for name in ('meter', 'usage', 'bill', 'payment'):
            self.assertIn(self.api().get(reverse(f'{name}-list')).status_code, (401, 403))

    def test_TC28_officer_reading_creates_bill_with_default_previous(self):
        self.make_usage(0, 10, datetime.date(2026, 10, 1))
        response = self.api(self.officer).post('/api/usages/', {
            'meter': self.meter.id, 'reading_date': '2026-11-01',
            'current_reading': '25.00',
        }, format='json')
        self.assertEqual(response.status_code, 201, response.data)
        self.assertEqual(Decimal(response.data['previous_reading']), Decimal('10.00'))
        self.assertEqual(Decimal(response.data['bill_amount']), Decimal('22.50'))
        self.assertEqual(Bill.objects.count(), 1)

    def test_TC29_reading_lower_than_previous_rejected_by_api(self):
        self.make_usage(0, 50, datetime.date(2026, 10, 1))
        response = self.api(self.officer).post('/api/usages/', {
            'meter': self.meter.id, 'reading_date': '2026-11-01',
            'current_reading': '20.00',
        }, format='json')
        self.assertEqual(response.status_code, 400)
        self.assertEqual(Bill.objects.count(), 0)

    def test_TC30_member_cannot_record_readings_or_create_meters(self):
        client = self.api(self.customer)
        self.assertEqual(client.post('/api/usages/', {
            'meter': self.meter.id, 'reading_date': '2026-11-01',
            'current_reading': '5',
        }, format='json').status_code, 403)
        self.assertEqual(client.post('/api/meters/', {
            'customer': self.customer.id, 'meter_number': 'X1',
            'installed_date': '2026-01-01',
        }, format='json').status_code, 403)

    def test_TC31_member_sees_only_own_bills_and_meters(self):
        self.make_bill()
        Meter.objects.create(customer=self.other, meter_number='MTR-002',
                             installed_date=datetime.date(2026, 1, 1))
        client = self.api(self.other)
        self.assertEqual(len(client.get('/api/bills/').data), 0)
        self.assertEqual(len(client.get('/api/meters/').data), 1)
        self.assertEqual(len(self.api(self.officer).get('/api/meters/').data), 2)

    def test_TC32_member_pays_own_bill_and_status_updates(self):
        bill = self.make_bill()
        response = self.api(self.customer).post('/api/payments/', {
            'bill': bill.id, 'amount': '10.00', 'method': 'evc', 'reference': 'EVC1',
        }, format='json')
        self.assertEqual(response.status_code, 201, response.data)
        self.assertEqual(response.data['bill_status'], 'partial')
        self.assertEqual(Decimal(response.data['bill_balance']), Decimal('12.50'))

    def test_TC33_member_cannot_pay_someone_elses_bill(self):
        bill = self.make_bill()
        response = self.api(self.other).post('/api/payments/', {
            'bill': bill.id, 'amount': '5.00',
        }, format='json')
        self.assertEqual(response.status_code, 403)

    def test_TC34_overpayment_rejected_by_api(self):
        bill = self.make_bill()
        response = self.api(self.officer).post('/api/payments/', {
            'bill': bill.id, 'amount': '99.00',
        }, format='json')
        self.assertEqual(response.status_code, 400)

    def test_TC35_only_administrator_can_delete_meter(self):
        self.assertEqual(self.api(self.officer).delete(f'/api/meters/{self.meter.id}/').status_code, 403)
        admin = User.objects.create_superuser('boss', password='Pass12345')
        self.assertEqual(self.api(admin).delete(f'/api/meters/{self.meter.id}/').status_code, 204)

    def test_TC36_dashboard_contains_billing_totals(self):
        bill = self.make_bill()
        Payment.objects.create(bill=bill, amount=Decimal('10.00'))
        data = self.api(self.customer).get('/api/dashboard/').data['billing']
        self.assertEqual(data['total_billed'], '22.50')
        self.assertEqual(data['outstanding'], '12.50')
        self.assertEqual(data['unpaid_bills'], 1)
