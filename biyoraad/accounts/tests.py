from django.contrib.auth.models import User
from django.test import Client, TestCase
from django.utils.crypto import get_random_string
from django.urls import reverse

from biyoraad.accounts.models import Profile


class AuthenticationTests(TestCase):
    def test_registration_creates_user_and_community_profile(self):
        password = get_random_string(20)
        response = self.client.post(reverse('register'), {
            'full_name': 'Test Member',
            'username': 'test-member@example.org',
            'phone_number': 'test-phone',
            'region': '26 June',
            'password1': password,
            'password2': password,
            'terms_accepted': 'on',
            'role': 'administrator',
        })

        self.assertRedirects(response, reverse('login'))
        user = User.objects.get(username='test-member@example.org')
        self.assertTrue(user.check_password(password))
        self.assertEqual(user.profile.role, 'community_member')
        self.assertEqual(user.profile.phone_number, 'test-phone')

    def test_login_and_logout_use_django_session(self):
        password = get_random_string(20)
        user = User.objects.create_user(
            username='member',
            email='member@example.org',
            password=password,
        )
        Profile.objects.create(user=user)

        response = self.client.post(reverse('login'), {
            'username': 'member@example.org',
            'password': password,
            'remember_me': 'on',
        })

        self.assertRedirects(response, '/dashboard.html')
        self.assertIn('_auth_user_id', self.client.session)

        response = self.client.post(reverse('logout'))

        self.assertRedirects(response, reverse('home'))
        self.assertNotIn('_auth_user_id', self.client.session)

    def test_water_officer_logs_in_to_role_dashboard(self):
        password = get_random_string(20)
        officer = User.objects.create_user(
            username='officer@example.org',
            email='officer@example.org',
            password=password,
        )
        Profile.objects.create(user=officer, role='water_officer')

        response = self.client.post(reverse('login'), {
            'username': 'officer@example.org',
            'password': password,
        })

        self.assertRedirects(response, '/dashboard.html')
        self.assertEqual(self.client.get('/dashboard.html').status_code, 200)

    def test_pages_require_login_and_check_roles(self):
        response = self.client.get('/report.html')
        self.assertEqual(response.status_code, 302)
        self.assertTrue(response['Location'].startswith('/login.html?next='))

        officer = User.objects.create_user(
            username='officer@example.org',
        )
        Profile.objects.create(user=officer, role='water_officer')
        self.client.force_login(officer)

        self.assertEqual(self.client.get('/manage-sources.html').status_code, 200)
        self.assertRedirects(
            self.client.get('/manage-locations.html'),
            '/dashboard.html',
        )
        response = self.client.get('/admin.html')
        self.assertRedirects(response, '/dashboard.html')

        member = User.objects.create_user(
            username='member@example.org',
        )
        Profile.objects.create(user=member)
        self.client.force_login(member)
        self.assertRedirects(
            self.client.get('/manage-reports.html'),
            '/dashboard.html',
        )
        self.assertRedirects(self.client.get('/admin.html'), '/dashboard.html')
        self.assertRedirects(
            self.client.get('/manage-locations.html'),
            '/dashboard.html',
        )

        administrator = User.objects.create_user(
            username='admin@example.org',
        )
        Profile.objects.create(user=administrator, role='administrator')
        self.client.force_login(administrator)
        self.assertEqual(self.client.get('/admin.html').status_code, 200)
        self.assertEqual(self.client.get('/manage-locations.html').status_code, 200)

    def test_profile_update_and_password_change(self):
        old_password = get_random_string(20)
        new_password = get_random_string(20)
        user = User.objects.create_user(
            username='member@example.org',
            email='member@example.org',
            password=old_password,
        )
        Profile.objects.create(user=user)
        self.client.force_login(user)

        response = self.client.get('/profile.html')
        self.assertEqual(response.status_code, 200)

        response = self.client.post(reverse('profile'), {
            'full_name': 'New Member Name',
            'email': 'new-member@example.org',
            'phone_number': 'test-phone-updated',
            'region': 'Gacan Libaax',
        })
        self.assertRedirects(response, reverse('profile'))
        user.refresh_from_db()
        self.assertEqual(user.username, 'new-member@example.org')
        self.assertEqual(user.profile.region, 'Gacan Libaax')

        response = self.client.post(reverse('change_password'), {
            'old_password': old_password,
            'new_password1': new_password,
            'new_password2': new_password,
        })
        self.assertRedirects(response, reverse('profile'))
        user.refresh_from_db()
        self.assertTrue(user.check_password(new_password))
        self.assertEqual(self.client.get('/profile.html').status_code, 200)

    def test_logout_requires_a_valid_csrf_token(self):
        user = User.objects.create_user(
            username='member@example.org',
        )
        Profile.objects.create(user=user)
        client = Client(enforce_csrf_checks=True)
        client.force_login(user)
        client.get('/dashboard.html')
        csrf_token = client.cookies['csrftoken'].value

        self.assertEqual(client.post(reverse('logout')).status_code, 403)
        response = client.post(reverse('logout'), {
            'csrfmiddlewaretoken': csrf_token,
        })

        self.assertRedirects(response, reverse('home'))
