from django.contrib.auth.models import User
from rest_framework.test import APITestCase

from biyoraad.accounts.models import Profile
from biyoraad.locations.models import District, Region, Town
from biyoraad.water_sources.models import WaterSource


class WaterSourceApiTests(APITestCase):
    def setUp(self):
        self.region = Region.objects.create(name='Maroodi Jeex')
        self.district = District.objects.create(
            name='Hargeisa',
            region=self.region,
        )
        self.town = Town.objects.create(
            name='Hargeisa',
            district=self.district,
        )
        self.source = WaterSource.objects.create(
            name='Community Well',
            source_type='well',
            region=self.region,
            district=self.district,
            town=self.town,
            latitude='9.560000',
            longitude='44.060000',
            availability_status='available',
            description='A community water well.',
        )
        self.manager = self.create_user('manager', 'water_officer')
        self.administrator = self.create_user('admin', 'administrator')
        self.member = self.create_user('member', 'community_member')

    def create_user(self, username, role):
        user = User.objects.create_user(
            username=username,
            email=f'{username}@example.org',
        )
        Profile.objects.create(user=user, role=role)
        return user

    def source_data(self):
        return {
            'name': 'New Spring',
            'source_type': 'spring',
            'region': self.region.id,
            'district': self.district.id,
            'town': self.town.id,
            'latitude': '9.570000',
            'longitude': '44.070000',
            'availability_status': 'low',
            'description': 'Seasonal spring.',
        }

    def test_list_detail_search_and_filters_return_database_sources(self):
        response = self.client.get('/api/water-sources/')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['region_name'], 'Maroodi Jeex')
        self.assertEqual(response.data[0]['district_name'], 'Hargeisa')
        self.assertEqual(response.data[0]['town_name'], 'Hargeisa')
        self.assertEqual(response.data[0]['latitude'], '9.560000')
        self.assertEqual(response.data[0]['longitude'], '44.060000')
        self.assertEqual(response.data[0]['availability_status'], 'available')

        response = self.client.get(
            '/api/water-sources/?search=Community&source_type=well'
            '&availability_status=available'
        )
        self.assertEqual(len(response.data), 1)

        response = self.client.get(f'/api/water-sources/?region={self.region.id}')
        self.assertEqual(len(response.data), 1)

        response = self.client.get(f'/api/water-sources/{self.source.id}/')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['name'], 'Community Well')

    def test_officer_can_create_and_update_but_cannot_delete(self):
        self.client.force_authenticate(self.manager)

        response = self.client.post('/api/water-sources/', self.source_data(), format='json')
        self.assertEqual(response.status_code, 201)
        source_id = response.data['id']

        response = self.client.patch(
            f'/api/water-sources/{source_id}/',
            {'availability_status': 'under_maintenance'},
            format='json',
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['availability_status'], 'under_maintenance')

        response = self.client.delete(f'/api/water-sources/{source_id}/')
        self.assertEqual(response.status_code, 403)
        self.assertTrue(WaterSource.objects.filter(pk=source_id).exists())

    def test_only_administrators_can_delete_and_members_cannot_write(self):
        self.client.force_authenticate(self.member)
        response = self.client.post('/api/water-sources/', self.source_data(), format='json')
        self.assertEqual(response.status_code, 403)

        self.client.force_authenticate(self.manager)
        response = self.client.delete(f'/api/water-sources/{self.source.id}/')
        self.assertEqual(response.status_code, 403)

        self.client.force_authenticate(self.administrator)
        response = self.client.delete(f'/api/water-sources/{self.source.id}/')
        self.assertEqual(response.status_code, 204)
        self.assertFalse(WaterSource.objects.filter(pk=self.source.id).exists())

    def test_invalid_location_hierarchy_is_rejected(self):
        other_region = Region.objects.create(name='Sahil')
        other_district = District.objects.create(
            name='Berbera',
            region=other_region,
        )
        self.client.force_authenticate(self.manager)

        data = self.source_data()
        data['district'] = other_district.id
        response = self.client.post('/api/water-sources/', data, format='json')

        self.assertEqual(response.status_code, 400)
        self.assertIn('district', response.data)

    def test_location_options_include_regions_and_towns(self):
        response = self.client.get('/api/locations/')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data[0]['districts'][0]['towns'][0]['name'], 'Hargeisa')

    def test_invalid_region_filter_returns_a_validation_error(self):
        response = self.client.get('/api/water-sources/?region=not-a-number')

        self.assertEqual(response.status_code, 400)
        self.assertIn('region', response.data)
