from django.contrib.auth.models import User
from rest_framework.test import APITestCase

from biyoraad.accounts.models import Profile
from biyoraad.water_sources.models import WaterSource
from .models import District, Region, Town


class LocationApiTests(APITestCase):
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
        self.admin = self.create_user('admin', 'administrator')
        self.officer = self.create_user('officer', 'water_officer')

    def create_user(self, username, role):
        user = User.objects.create_user(
            username=username,
            email=f'{username}@example.org',
        )
        Profile.objects.create(user=user, role=role)
        return user

    def test_public_lists_filter_by_parent_and_return_nested_options(self):
        other_region = Region.objects.create(name='Sahil')
        District.objects.create(name='Berbera', region=other_region)

        response = self.client.get('/api/regions/')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 2)

        response = self.client.get(f'/api/districts/?region={self.region.id}')
        self.assertEqual(response.status_code, 200)
        self.assertEqual([item['name'] for item in response.data], ['Hargeisa'])

        response = self.client.get(f'/api/towns/?district={self.district.id}')
        self.assertEqual(response.status_code, 200)
        self.assertEqual([item['name'] for item in response.data], ['Hargeisa'])

        response = self.client.get('/api/locations/')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.data[0]['districts'][0]['towns'][0]['name'],
            'Hargeisa',
        )

    def test_administrator_can_create_update_and_delete_each_location(self):
        self.client.force_authenticate(self.admin)

        response = self.client.post('/api/regions/', {'name': 'Sanaag'}, format='json')
        self.assertEqual(response.status_code, 201)
        region_id = response.data['id']
        response = self.client.patch(
            f'/api/regions/{region_id}/',
            {'name': 'Sanaag East'},
            format='json',
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['name'], 'Sanaag East')

        response = self.client.post(
            '/api/districts/',
            {'name': 'Ceerigaabo', 'region': region_id},
            format='json',
        )
        self.assertEqual(response.status_code, 201)
        district_id = response.data['id']
        response = self.client.patch(
            f'/api/districts/{district_id}/',
            {'name': 'Ceerigaabo District'},
            format='json',
        )
        self.assertEqual(response.status_code, 200)

        response = self.client.post(
            '/api/towns/',
            {'name': 'Ceerigaabo Town', 'district': district_id},
            format='json',
        )
        self.assertEqual(response.status_code, 201)
        town_id = response.data['id']
        response = self.client.patch(
            f'/api/towns/{town_id}/',
            {'name': 'Ceerigaabo'},
            format='json',
        )
        self.assertEqual(response.status_code, 200)

        self.assertEqual(self.client.delete(f'/api/towns/{town_id}/').status_code, 204)
        self.assertEqual(
            self.client.delete(f'/api/districts/{district_id}/').status_code,
            204,
        )
        self.assertEqual(self.client.delete(f'/api/regions/{region_id}/').status_code, 204)

    def test_only_administrators_can_write_and_locations_used_by_sources_are_protected(self):
        self.client.force_authenticate(self.officer)
        response = self.client.post('/api/regions/', {'name': 'Sanaag'}, format='json')
        self.assertEqual(response.status_code, 403)

        WaterSource.objects.create(
            name='Community Well',
            source_type='well',
            region=self.region,
            district=self.district,
            town=self.town,
            latitude='9.560000',
            longitude='44.060000',
            availability_status='available',
        )
        self.client.force_authenticate(self.admin)
        response = self.client.delete(f'/api/regions/{self.region.id}/')
        self.assertEqual(response.status_code, 400)
        self.assertIn('detail', response.data)
        self.assertTrue(Region.objects.filter(pk=self.region.id).exists())

    def test_invalid_parent_filter_is_rejected(self):
        response = self.client.get('/api/districts/?region=invalid')

        self.assertEqual(response.status_code, 400)
        self.assertIn('region', response.data)

    def test_locations_used_by_sources_cannot_be_moved_to_break_the_hierarchy(self):
        other_region = Region.objects.create(name='Sahil')
        other_district = District.objects.create(
            name='Berbera',
            region=other_region,
        )
        self.client.force_authenticate(self.admin)
        WaterSource.objects.create(
            name='Community Well',
            source_type='well',
            region=self.region,
            district=self.district,
            town=self.town,
            latitude='9.560000',
            longitude='44.060000',
            availability_status='available',
        )

        response = self.client.patch(
            f'/api/districts/{self.district.id}/',
            {'region': other_region.id},
            format='json',
        )
        self.assertEqual(response.status_code, 400)
        self.assertIn('region', response.data)

        response = self.client.patch(
            f'/api/towns/{self.town.id}/',
            {'district': other_district.id},
            format='json',
        )
        self.assertEqual(response.status_code, 400)
        self.assertIn('district', response.data)


class SeedLocationsTests(APITestCase):
    def test_seed_creates_maroodi_jeex_structure_and_is_repeatable(self):
        from django.core.management import call_command

        call_command('seed_locations')
        call_command('seed_locations')

        region = Region.objects.get(name='Maroodi Jeex')
        self.assertEqual(region.districts.count(), 19)
        hargeisa = region.districts.get(name='Hargeisa')
        self.assertEqual(hargeisa.towns.count(), 9)
        self.assertTrue(hargeisa.towns.filter(name='Gacmo Dheere').exists())
        wajaale = region.districts.get(name='Wajaale')
        self.assertEqual([t.name for t in wajaale.towns.all()], ['Wajaale'])
