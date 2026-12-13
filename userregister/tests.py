from django.test import SimpleTestCase


class LegacyRegistrationRouteTests(SimpleTestCase):
    def test_public_legacy_registration_route_is_disabled(self):
        response = self.client.post('/register/', data={
            'name': 'unapproved-admin',
            'real_name': 'Unauthorized Admin',
            'password1': 'StrongPass123',
            'password2': 'StrongPass123',
        })

        self.assertEqual(response.status_code, 404)
