from django.contrib.auth.models import User
from django.urls import reverse
from rest_framework.test import APITestCase

from biyoraad.accounts.models import Profile
from biyoraad.locations.models import District, Region, Town
from biyoraad.water_sources.models import WaterSource

from .models import Report


class ReportApiTests(APITestCase):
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
        self.other_town = Town.objects.create(
            name='Sheikh',
            district=self.district,
        )
        self.source = WaterSource.objects.create(
            name='Community well',
            source_type='well',
            region=self.region,
            district=self.district,
            town=self.town,
            latitude='10.4396',
            longitude='45.0143',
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

    def create_user(self, username, role='community_member'):
        user = User.objects.create_user(
            username=username,
            email=username,
        )
        Profile.objects.create(user=user, role=role)
        return user

    def create_report(self, user, **values):
        defaults = {
            'title': 'Water point is dry',
            'description': 'The water point has been dry for two days.',
            'report_type': 'water_shortage',
            'location': self.town,
        }
        defaults.update(values)
        return Report.objects.create(submitted_by=user, **defaults)

    def test_member_can_submit_report_with_optional_source(self):
        self.client.force_authenticate(user=self.member)

        response = self.client.post(reverse('report-list'), {
            'title': 'Broken pump',
            'description': 'The pump is broken and no water is coming out.',
            'report_type': 'broken_water_point',
            'town': self.town.id,
            'water_source': self.source.id,
            'submitted_by': self.other_member.id,
            'status': 'resolved',
        }, format='json')

        self.assertEqual(response.status_code, 201)
        report = Report.objects.get()
        self.assertEqual(report.submitted_by, self.member)
        self.assertEqual(report.status, 'pending')
        self.assertEqual(report.location, self.town)
        self.assertEqual(report.water_source, self.source)
        self.assertTrue(response.data['date_submitted'])
        self.assertEqual(response.data['region'], self.region.id)
        self.assertEqual(response.data['district'], self.district.id)
        self.assertEqual(response.data['town'], self.town.id)

        response = self.client.post(reverse('report-list'), {
            'title': 'Other issue',
            'description': 'There is another problem at this town.',
            'report_type': 'other',
            'town': self.town.id,
        }, format='json')

        self.assertEqual(response.status_code, 201)
        self.assertIsNone(response.data['water_source'])

    def test_member_sees_only_own_reports(self):
        own_report = self.create_report(self.member)
        other_report = self.create_report(self.other_member, title='Other member')
        self.client.force_authenticate(user=self.member)

        response = self.client.get(reverse('report-list'))

        self.assertEqual(response.status_code, 200)
        self.assertEqual([item['id'] for item in response.data], [own_report.id])
        self.assertEqual(
            self.client.get(
                reverse('report-detail', args=[other_report.id]),
            ).status_code,
            404,
        )

    def test_administrator_and_officer_can_view_all_and_update_status(self):
        first_report = self.create_report(self.member)
        self.create_report(self.other_member, title='Second member')

        for staff_user in (self.officer, self.administrator):
            self.client.force_authenticate(user=staff_user)
            response = self.client.get(reverse('report-list'))
            self.assertEqual(response.status_code, 200)
            self.assertEqual(len(response.data), 2)

            response = self.client.patch(
                reverse('report-detail', args=[first_report.id]),
                {'status': 'under_review'},
                format='json',
            )
            self.assertEqual(response.status_code, 200)
            self.assertEqual(response.data['status'], 'under_review')

    def test_only_staff_can_update_status_and_only_status_is_editable(self):
        report = self.create_report(self.member)
        self.client.force_authenticate(user=self.member)

        response = self.client.patch(
            reverse('report-detail', args=[report.id]),
            {'status': 'resolved'},
            format='json',
        )
        self.assertEqual(response.status_code, 403)

        self.client.force_authenticate(user=self.officer)
        response = self.client.post(reverse('report-list'), {
            'title': 'Officer submitted report',
            'description': 'Only a Community Member can submit reports.',
            'report_type': 'other',
            'town': self.town.id,
        }, format='json')
        self.assertEqual(response.status_code, 403)

        response = self.client.patch(
            reverse('report-detail', args=[report.id]),
            {'status': 'invalid-status'},
            format='json',
        )
        self.assertEqual(response.status_code, 400)
        report.refresh_from_db()
        self.assertEqual(report.status, 'pending')

        response = self.client.patch(
            reverse('report-detail', args=[report.id]),
            {'status': 'resolved', 'title': 'Changed title'},
            format='json',
        )
        self.assertEqual(response.status_code, 400)
        report.refresh_from_db()
        self.assertEqual(report.status, 'pending')
        self.assertEqual(report.title, 'Water point is dry')

    def test_source_must_belong_to_selected_town(self):
        self.client.force_authenticate(user=self.member)

        response = self.client.post(reverse('report-list'), {
            'title': 'Wrong source location',
            'description': 'This source is not in the selected town.',
            'report_type': 'other',
            'town': self.other_town.id,
            'water_source': self.source.id,
        }, format='json')

        self.assertEqual(response.status_code, 400)
        self.assertIn('water_source', response.data)

    def test_anonymous_users_cannot_view_or_submit_reports(self):
        response = self.client.get(reverse('report-list'))
        self.assertEqual(response.status_code, 403)

        response = self.client.post(reverse('report-list'), {}, format='json')
        self.assertEqual(response.status_code, 403)
