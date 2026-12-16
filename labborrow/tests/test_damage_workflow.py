from types import SimpleNamespace
from django.test import TestCase
from rest_framework.test import APIRequestFactory, force_authenticate
from labborrow.models import MaterialModel, BorrowModel, DamageModel
from labborrow.views import DamageView, DamageActionView
from staff.models import ListModel
from userprofile.models import Users
from datetime import date, timedelta


class DamageWorkflowTests(TestCase):
    def setUp(self):
        self.openid = 'damage-test-tenant'
        self.sales = ListModel.objects.create(
            openid=self.openid, staff_name='sales1', staff_type='Sales', real_name='销售甲'
        )
        self.admin = ListModel.objects.create(
            openid=self.openid, staff_name='admin1', staff_type='Admin', real_name='管理员甲'
        )
        self.sales_user = Users.objects.create(
            name='sales1', openid=self.openid, appid='damage-app',
            t_code='damage-sales-session', ip='127.0.0.1', developer=False
        )
        self.admin_user = Users.objects.create(
            name='admin1', openid=self.openid, appid='damage-app',
            t_code='damage-admin-session', ip='127.0.0.1', developer=False
        )
        self.material = MaterialModel.objects.create(
            openid=self.openid, product_type='相机', product_name='测试相机',
            serial_no='D1', barcode='BD1', status='borrowed', creater='sales1'
        )
        self.borrow = BorrowModel.objects.create(
            openid=self.openid, material_id=self.material.id, barcode='BD1',
            product_type='相机', product_name='测试相机', serial_no='D1',
            borrower_name='sales1', borrower_staff_id=self.sales.id,
            due_date=date.today() + timedelta(days=7), status='borrowed',
            creater='sales1'
        )

    def _auth(self, user, staff, data=None):
        request = APIRequestFactory().post('/labborrow/damage/', data or {}, format='json')
        request.META['HTTP_OPERATOR'] = str(staff.id)
        force_authenticate(
            request, user=user,
            token=SimpleNamespace(openid=self.openid, name=user.name, appid='damage-app')
        )
        return request

    def test_sales_submit_requires_approval(self):
        request = self._auth(self.sales_user, self.sales, {
            'borrow_id': self.borrow.id,
            'reason': '屏幕损坏',
        })
        response = DamageView.as_view()(request)
        self.assertEqual(response.status_code, 200)
        self.material.refresh_from_db()
        self.borrow.refresh_from_db()
        self.assertEqual(self.material.status, 'pending_damage')
        self.assertEqual(self.borrow.status, 'borrowed')
        self.assertEqual(DamageModel.objects.filter(status='pending').count(), 1)

    def test_admin_submit_applies_immediately(self):
        # 管理员可对任意借用行直接报损生效
        request = self._auth(self.admin_user, self.admin, {
            'borrow_id': self.borrow.id,
            'reason': '严重损坏无法使用',
        })
        response = DamageView.as_view()(request)
        self.assertEqual(response.status_code, 200)
        self.material.refresh_from_db()
        self.borrow.refresh_from_db()
        self.assertEqual(self.material.status, 'maintenance')
        self.assertEqual(self.borrow.status, 'converted_to_damage')
        self.assertEqual(DamageModel.objects.filter(status='approved').count(), 1)

    def test_reject_restores_borrowed(self):
        request = self._auth(self.sales_user, self.sales, {
            'borrow_id': self.borrow.id,
            'reason': '待驳回',
        })
        self.assertEqual(DamageView.as_view()(request).status_code, 200)
        obj = DamageModel.objects.get(status='pending')
        action_req = APIRequestFactory().post(
            f'/labborrow/damage/{obj.id}/action/',
            {'action': 'reject', 'remark': '证据不足'},
            format='json'
        )
        action_req.META['HTTP_OPERATOR'] = str(self.admin.id)
        force_authenticate(
            action_req, user=self.admin_user,
            token=SimpleNamespace(openid=self.openid, name='admin1', appid='damage-app')
        )
        resp = DamageActionView.as_view()(action_req, pk=obj.id)
        self.assertEqual(resp.status_code, 200)
        self.material.refresh_from_db()
        self.borrow.refresh_from_db()
        self.assertEqual(self.material.status, 'borrowed')
        self.assertEqual(self.borrow.status, 'borrowed')
