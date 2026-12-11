from django.contrib.auth import authenticate
from django.contrib.auth.hashers import check_password
from django.test import TestCase
from rest_framework.test import APIRequestFactory

from staff.apply_models import RegisterApplyModel
from staff.apply_views import RegisterApplyView
from staff.models import ListModel
from staff.account_sync import ensure_login_user
from staff.roles import MASTER


class RegistrationPasswordTests(TestCase):
    def test_registration_stores_a_hash_and_approval_keeps_password_login(self):
        ListModel.objects.create(
            openid='registration-tenant',
            staff_name='system-owner',
            staff_type=MASTER,
        )
        request = APIRequestFactory().post('/staff/apply/', {
            'apply_type': 'admin',
            'name': 'new-admin',
            'real_name': 'New Admin',
            'email': 'admin@example.com',
            'password1': 'StrongPass123',
            'password2': 'StrongPass123',
        })

        response = RegisterApplyView.as_view()(request)

        self.assertEqual(response.status_code, 200)
        application = RegisterApplyModel.objects.get(hiklink='new-admin')
        self.assertNotEqual(application.password, 'StrongPass123')
        self.assertTrue(check_password('StrongPass123', application.password))

        ensure_login_user(
            application.hiklink,
            application.password,
            application.openid,
            password_is_hashed=True,
        )
        self.assertIsNotNone(authenticate(username='new-admin', password='StrongPass123'))
