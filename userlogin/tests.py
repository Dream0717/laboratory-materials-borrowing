import json

from django.contrib.auth.models import User
from django.test import Client, TestCase

from staff.models import ListModel
from userprofile.models import Users


class LoginCsrfTests(TestCase):
    def test_homepage_sets_csrf_cookie_for_browser_login(self):
        client = Client(enforce_csrf_checks=True)
        response = client.get('/')

        self.assertEqual(response.status_code, 200)
        self.assertIn('csrftoken', client.cookies)

    def test_login_accepts_csrf_token_issued_by_homepage(self):
        client = Client(enforce_csrf_checks=True)
        client.get('/')
        user = User.objects.create_user(username='csrf-login', password='correct-password')
        ListModel.objects.create(
            openid='csrf-login-tenant',
            staff_name='csrf-login',
            staff_type='Admin',
        )
        Users.objects.create(
            user_id=user.id,
            name='csrf-login',
            openid='csrf-login-tenant',
            appid='csrf-login-app',
            t_code='csrf-login-session',
            ip='127.0.0.1',
        )

        response = client.post(
            '/login/',
            data=json.dumps({'name': 'csrf-login', 'password': 'correct-password'}),
            content_type='application/json',
            HTTP_X_CSRFTOKEN=client.cookies['csrftoken'].value,
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn('openid', response.json()['data'])
        self.assertGreaterEqual(len(response.json()['data']['session']), 40)
        profile = Users.objects.get(name='csrf-login')
        self.assertEqual(profile.t_code, response.json()['data']['session'])

    def test_login_allows_mini_program_request_without_csrf_cookie(self):
        client = Client(enforce_csrf_checks=True)
        user = User.objects.create_user(username='miniapp-login', password='correct-password')
        ListModel.objects.create(
            openid='miniapp-login-tenant',
            staff_name='miniapp-login',
            staff_type='Admin',
        )
        Users.objects.create(
            user_id=user.id,
            name='miniapp-login',
            openid='miniapp-login-tenant',
            appid='miniapp-login-app',
            t_code='miniapp-login-session',
            ip='127.0.0.1',
        )

        response = client.post(
            '/login/',
            data=json.dumps({'name': 'miniapp-login', 'password': 'correct-password'}),
            content_type='application/json',
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()['code'], '200')
        self.assertEqual(response.json()['data']['openid'], 'miniapp-login-tenant')
        self.assertGreaterEqual(len(response.json()['data']['session']), 40)

    def test_login_missing_user_returns_clear_error(self):
        client = Client(enforce_csrf_checks=True)
        client.get('/')
        response = client.post(
            '/login/',
            data=json.dumps({'name': 'no-such-user-xyz', 'password': 'whatever'}),
            content_type='application/json',
            HTTP_X_CSRFTOKEN=client.cookies['csrftoken'].value,
        )
        self.assertEqual(response.status_code, 400)
        body = response.json()
        self.assertEqual(body['detail'], '账号不存在或已删除')
        self.assertEqual(body['msg'], '账号不存在或已删除')
