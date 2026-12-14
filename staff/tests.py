from django.contrib.auth import authenticate
from django.contrib.auth.hashers import check_password
from django.test import TestCase
from rest_framework.test import APIClient, APIRequestFactory

from staff.apply_models import RegisterApplyModel
from staff.apply_views import RegisterApplyView
from staff.models import ListModel
from staff.account_sync import ensure_login_user
from staff.roles import MASTER
from userprofile.models import Users


class RegistrationPasswordTests(TestCase):
    def test_registration_stores_a_hash_and_approval_keeps_password_login(self):
        ListModel.objects.create(
            openid='registration-tenant',
            staff_name='system-owner',
            staff_type=MASTER,
        )
        request = APIRequestFactory().post('/staff/apply/', {
            'apply_type': 'user',
            'name': 'new-user',
            'real_name': 'New User',
            'email': 'user@example.com',
            'staff_type': 'Sales',
            'password1': 'StrongPass123',
            'password2': 'StrongPass123',
        })

        response = RegisterApplyView.as_view()(request)

        self.assertEqual(response.status_code, 200)
        application = RegisterApplyModel.objects.get(hiklink='new-user')
        self.assertNotEqual(application.password, 'StrongPass123')
        self.assertTrue(check_password('StrongPass123', application.password))

        ensure_login_user(
            application.hiklink,
            application.password,
            application.openid,
            password_is_hashed=True,
        )
        self.assertIsNotNone(authenticate(username='new-user', password='StrongPass123'))

    def test_admin_self_registration_is_rejected(self):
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

        detail = str(response.data.get('detail') or '')
        self.assertIn('system', detail.lower())
        self.assertFalse(RegisterApplyModel.objects.filter(hiklink='new-admin').exists())


class TenantCredentialAuthorizationTests(TestCase):
    def setUp(self):
        self.tenant_token = 'shared-tenant-key'
        self.master = ListModel.objects.create(
            openid=self.tenant_token,
            staff_name='master-user',
            staff_type=MASTER,
        )
        self.member = ListModel.objects.create(
            openid=self.tenant_token,
            staff_name='regular-user',
            staff_type='Sales',
        )
        Users.objects.create(
            user_id=1,
            name='master-user',
            openid=self.tenant_token,
            appid='master-app',
            t_code='master-session',
            ip='',
            developer=True,
        )
        Users.objects.create(
            user_id=2,
            name='regular-user',
            openid=self.tenant_token,
            appid='regular-app',
            t_code='regular-session',
            ip='',
            developer=False,
        )
        self.client = APIClient()

    def test_public_tenant_endpoint_never_discloses_authentication_token(self):
        response = self.client.get('/staff/public/tenant/')

        self.assertEqual(response.status_code, 200)
        self.assertNotIn('openid', response.data)

    def test_operator_header_cannot_switch_member_into_master(self):
        response = self.client.get(
            '/staff/me/',
            HTTP_TOKEN=self.tenant_token,
            HTTP_OPERATOR=str(self.master.id),
            HTTP_SESSION='regular-session',
        )

        self.assertEqual(response.data.get('status_code'), 401)

    def test_protected_api_requires_a_valid_session(self):
        response = self.client.get(
            '/staff/me/',
            HTTP_TOKEN=self.tenant_token,
            HTTP_OPERATOR=str(self.member.id),
        )

        self.assertEqual(response.data.get('status_code'), 401)

    def test_valid_member_session_keeps_member_role(self):
        response = self.client.get(
            '/staff/me/',
            HTTP_TOKEN=self.tenant_token,
            HTTP_OPERATOR=str(self.member.id),
            HTTP_SESSION='regular-session',
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data.get('staff_type'), 'Sales')

    def test_role_headers_do_not_change_database_role(self):
        response = self.client.get(
            '/staff/me/',
            HTTP_TOKEN=self.tenant_token,
            HTTP_OPERATOR=str(self.member.id),
            HTTP_SESSION='regular-session',
            HTTP_STAFF_TYPE='Master',
            HTTP_ROLE='Master',
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data.get('staff_type'), 'Sales')

    def test_direct_admin_url_cannot_be_opened_with_tenant_token_alone(self):
        response = self.client.get(
            '/labborrow/oplog/?role=Master',
            HTTP_TOKEN=self.tenant_token,
            HTTP_OPERATOR=str(self.master.id),
        )

        self.assertEqual(response.data.get('status_code'), 401)
