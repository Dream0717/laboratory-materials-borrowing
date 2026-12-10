from types import SimpleNamespace

from django.test import TestCase
from rest_framework.test import APIRequestFactory, force_authenticate

from labborrow.models import OperationLogModel
from labborrow.views import OperationLogView
from staff.models import ListModel
from userprofile.models import Users


class OperationLogDisplayTests(TestCase):
    def setUp(self):
        self.openid = 'oplog-display-test-tenant'
        self.staff = ListModel.objects.create(
            openid=self.openid,
            staff_name='admin',
            staff_type='Admin',
        )
        self.user = Users.objects.create(
            name='admin',
            openid=self.openid,
            appid='oplog-display-test-app',
            t_code='oplog-display-test-session',
            ip='127.0.0.1',
            developer=False,
        )

    def test_legacy_method_path_action_is_shown_as_a_readable_action(self):
        OperationLogModel.objects.create(
            openid=self.openid,
            actor_staff_id=self.staff.id,
            actor_name='admin',
            actor_role='Admin',
            module='labborrow',
            action='POST /labborrow/material/',
            method='POST',
            path='/labborrow/material/',
            status_code=200,
        )
        request = APIRequestFactory().get('/labborrow/oplog/')
        request.META['HTTP_OPERATOR'] = str(self.staff.id)
        force_authenticate(
            request,
            user=self.user,
            token=SimpleNamespace(openid=self.openid, name='admin', appid='oplog-display-test-app'),
        )

        response = OperationLogView.as_view()(request)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['results'][0]['action'], '新增物料')
