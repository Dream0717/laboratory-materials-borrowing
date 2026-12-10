from datetime import date, timedelta
from types import SimpleNamespace

from django.test import TestCase
from rest_framework.test import APIRequestFactory, force_authenticate

from labborrow.models import BorrowModel
from labborrow.views import BorrowViewSet
from staff.models import ListModel
from userprofile.models import Users


class BorrowListTests(TestCase):
    def setUp(self):
        self.openid = 'borrow-list-test-tenant'
        self.staff = ListModel.objects.create(
            openid=self.openid,
            staff_name='borrower',
            staff_type='Sales',
        )
        self.user = Users.objects.create(
            name='borrower',
            openid=self.openid,
            appid='borrow-list-test-app',
            t_code='borrow-list-test-session',
            ip='127.0.0.1',
            developer=False,
        )
        self.borrow = BorrowModel.objects.create(
            material_id=1,
            barcode='TEST-BARCODE',
            product_type='相机',
            product_name='测试相机',
            serial_no='TEST-001',
            borrower_name='borrower',
            borrower_staff_id=self.staff.id,
            due_date=date.today() + timedelta(days=7),
            creater='borrower',
            openid=self.openid,
        )

    def test_regular_user_can_see_their_submitted_borrow_request(self):
        request = APIRequestFactory().get('/labborrow/borrow/', {'max_page': 500, 'mine': 1})
        request.META['HTTP_OPERATOR'] = str(self.staff.id)
        force_authenticate(
            request,
            user=self.user,
            token=SimpleNamespace(openid=self.openid, name='borrower', appid='borrow-list-test-app'),
        )

        response = BorrowViewSet.as_view({'get': 'list'})(request)

        self.assertEqual(response.status_code, 200)
        self.assertEqual([row['id'] for row in response.data['results']], [self.borrow.id])
