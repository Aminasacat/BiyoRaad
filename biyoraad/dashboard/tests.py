from django.contrib.auth.models import User
from django.urls import reverse
from rest_framework.test import APITestCase

from biyoraad.accounts.models import Profile
from biyoraad.locations.models import District, Region, Town
from biyoraad.reports.models import Report
from biyoraad.water_sources.models import WaterSource


class DashboardApiTests(APITestCase):
    def setUp(self):
        self.region = Region.objects.create(name='Sahil')
        self.district = District.objects.create(
            name='Berbera',
            region=self.region,
        )
        self.town = Town.objects.create(
            name='Berbera',
            district=self.district,
        )
        self.other_region = Region.objects.create(name='Awdal')
        self.other_district = District.objects.create(
            name='Borama',
            region=self.other_region,
        )
        self.other_town = Town.objects.create(
            name='Borama',
            district=self.other_district,
        )
        WaterSource.objects.create(
            name='Community well',
            source_type='well',
            region=self.region,
            district=self.district,
            town=self.town,
            latitude='10.4396',
            longitude='45.0143',
            availability_status='available',
        )
        WaterSource.objects.create(
            name='Borama borehole',
            source_type='borehole',
            region=self.other_region,
            district=self.other_district,
            town=self.other_town,
            latitude='9.9420',
            longitude='43.1880',
            availability_status='low',
        )
        self.member = self.create_user('member@example.org')
        self.other_member = self.create_user('other@example.org')
        self.officer = self.create_user(
            'officer@example.org',
            role='water_officer',
        )
        self.administrator = self.create_user(
            'admin@example.org',
            role='administrator',
        )
        self.member_report = self.create_report(self.member, 'pending')
        self.create_report(self.other_member, 'resolved')
        self.create_report(self.officer, 'under_review')

    def create_user(self, username, role='community_member'):
        user = User.objects.create_user(
            username=username,
            email=username,
        )
        Profile.objects.create(user=user, role=role)
        return user

    def create_report(self, user, report_status):
        return Report.objects.create(
            title=f'{report_status} report',
            description='A community report for dashboard totals.',
            report_type='other',
            location=self.town,
            submitted_by=user,
            status=report_status,
        )

    def test_administrator_receives_database_totals_and_chart_counts(self):
        self.client.force_authenticate(user=self.administrator)

        response = self.client.get(reverse('dashboard-summary'))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['role'], 'administrator')
        self.assertEqual(response.data['total_users'], User.objects.count())
        self.assertEqual(response.data['total_sources'], 2)
        self.assertEqual(response.data['available_sources'], 1)
        self.assertEqual(response.data['total_reports'], 3)
        self.assertEqual(response.data['pending_reports'], 1)
        self.assertEqual(response.data['resolved_reports'], 1)
        self.assertEqual(response.data['regions_covered'], 2)
        self.assertEqual(
            {item['status']: item['count'] for item in response.data['report_status']},
            {
                'pending': 1,
                'under_review': 1,
                'resolved': 1,
                'rejected': 0,
            },
        )
        self.assertEqual(
            {item['status']: item['count'] for item in response.data['source_availability']},
            {
                'available': 1,
                'low': 1,
                'empty': 0,
                'under_maintenance': 0,
            },
        )
        self.assertEqual(len(response.data['recent_reports']), 3)

    def test_water_officer_sees_all_reports_without_user_count(self):
        self.client.force_authenticate(user=self.officer)

        response = self.client.get(reverse('dashboard-summary'))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['role'], 'water_officer')
        self.assertEqual(response.data['total_reports'], 3)
        self.assertEqual(len(response.data['recent_reports']), 3)
        self.assertNotIn('total_users', response.data)

    def test_community_member_sees_only_personal_report_statistics(self):
        self.client.force_authenticate(user=self.member)

        response = self.client.get(reverse('dashboard-summary'))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['role'], 'community_member')
        self.assertEqual(response.data['total_sources'], 2)
        self.assertEqual(response.data['total_reports'], 1)
        self.assertEqual(response.data['pending_reports'], 1)
        self.assertEqual(response.data['resolved_reports'], 0)
        self.assertEqual(len(response.data['recent_reports']), 1)
        self.assertEqual(
            response.data['recent_reports'][0]['id'],
            self.member_report.id,
        )
        self.assertNotIn('total_users', response.data)

    def test_anonymous_users_cannot_read_dashboard_data(self):
        response = self.client.get(reverse('dashboard-summary'))

        self.assertEqual(response.status_code, 403)
