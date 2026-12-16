from io import BytesIO
from types import SimpleNamespace

from django.test import TestCase
from openpyxl import load_workbook
from rest_framework.test import APIRequestFactory, force_authenticate

from labborrow.models import MaterialModel
from labborrow.views import MaterialSerialExportView, request_is_system
from staff.models import ListModel
from staff.roles import ADMIN, MASTER
from userprofile.models import Users


class MaterialSerialExportTests(TestCase):
    def setUp(self):
        self.openid = 'serial-export-tenant'
        self.master = ListModel.objects.create(
            openid=self.openid,
            staff_name='system-user',
            staff_type=MASTER,
        )
        self.admin = ListModel.objects.create(
            openid=self.openid,
            staff_name='admin-user',
            staff_type=ADMIN,
        )
        self.users = {
            name: Users.objects.create(
                name=name,
                openid=self.openid,
                appid=f'{name}-app',
                t_code=f'{name}-token',
                ip='127.0.0.1',
                developer=False,
            )
            for name in ('system-user', 'admin-user')
        }
        self.factory = APIRequestFactory()

    def request_as(self, staff, user, ids=None):
        query = {'ids': ids} if ids is not None else {}
        request = self.factory.get('/labborrow/material/export_serials/', query)
        force_authenticate(
            request,
            user=user,
            token=SimpleNamespace(openid=self.openid, name=staff.staff_name, appid=f'{staff.staff_name}-app'),
        )
        return MaterialSerialExportView.as_view()(request)

    def test_system_downloads_two_column_workbook_with_last_nine_characters(self):
        MaterialModel.objects.create(
            openid=self.openid,
            product_type='相机',
            product_name='测试设备',
            serial_no='PREFIX123456789',
            barcode='测试设备PREFIX123456789',
            creater='system-user',
        )
        MaterialModel.objects.create(
            openid=self.openid,
            product_type='相机',
            product_name='零前缀设备',
            serial_no='PREFIX000012345',
            barcode='零前缀设备PREFIX000012345',
            creater='system-user',
        )
        MaterialModel.objects.create(
            openid='another-tenant',
            product_type='相机',
            product_name='其他设备',
            serial_no='OTHER123456789',
            barcode='OTHER123456789',
            creater='other',
        )
        MaterialModel.objects.create(
            openid=self.openid,
            product_type='相机',
            product_name='已删除设备',
            serial_no='DELETED123456789',
            barcode='DELETED123456789',
            creater='system-user',
            is_delete=True,
        )

        response = self.request_as(self.master, self.users['system-user'])

        self.assertEqual(response.status_code, 200)
        self.assertIn("filename*=utf-8''", response['Content-Disposition'])
        workbook = load_workbook(BytesIO(b''.join(response.streaming_content)), read_only=True)
        rows = list(workbook.active.values)
        self.assertEqual(rows, [
            ('序列号', '显示值'),
            ('PREFIX000012345', '000012345'),
            ('PREFIX123456789', '123456789'),
        ])

    def test_admin_cannot_export_product_serials(self):
        self.assertFalse(request_is_system(SimpleNamespace(
            auth=SimpleNamespace(openid=self.openid, name=self.admin.staff_name),
            META={},
        )))
        response = self.request_as(self.admin, self.users['admin-user'])

        self.assertEqual(response.status_code, 403)

    def test_system_can_export_only_selected_serials(self):
        first = MaterialModel.objects.create(
            openid=self.openid,
            product_type='相机',
            product_name='第一台设备',
            serial_no='MVCL04291GCUD7467361',
            barcode='第一台设备MVCL04291GCUD7467361',
            creater='system-user',
        )
        MaterialModel.objects.create(
            openid=self.openid,
            product_type='相机',
            product_name='第二台设备',
            serial_no='MVCL04291GCUD7467362',
            barcode='第二台设备MVCL04291GCUD7467362',
            creater='system-user',
        )

        response = self.request_as(
            self.master,
            self.users['system-user'],
            ids=str(first.id),
        )

        workbook = load_workbook(BytesIO(b''.join(response.streaming_content)), read_only=True)
        rows = list(workbook.active.values)
        self.assertEqual(rows, [('序列号', '显示值'), ('MVCL04291GCUD7467361', 'UD7467361')])

    def test_selected_ids_must_belong_to_the_current_tenant(self):
        other = MaterialModel.objects.create(
            openid='another-tenant',
            product_type='相机',
            product_name='其他租户设备',
            serial_no='MVCL04291GCUD7467361',
            barcode='MVCL04291GCUD7467361',
            creater='other',
        )

        response = self.request_as(
            self.master,
            self.users['system-user'],
            ids=str(other.id),
        )

        self.assertEqual(response.status_code, 404)

    def test_admin_can_export_one_serial_but_not_a_selection(self):
        first = MaterialModel.objects.create(
            openid=self.openid,
            product_type='相机',
            product_name='第一台设备',
            serial_no='MVCL04291GCUD7467361',
            barcode='MVCL04291GCUD7467361',
            creater='system-user',
        )
        second = MaterialModel.objects.create(
            openid=self.openid,
            product_type='相机',
            product_name='第二台设备',
            serial_no='MVCL04291GCUD7467362',
            barcode='MVCL04291GCUD7467362',
            creater='system-user',
        )

        one_response = self.request_as(
            self.admin,
            self.users['admin-user'],
            ids=str(first.id),
        )
        workbook = load_workbook(BytesIO(b''.join(one_response.streaming_content)), read_only=True)
        self.assertEqual(list(workbook.active.values), [
            ('序列号', '显示值'),
            ('MVCL04291GCUD7467361', 'UD7467361'),
        ])

        multi_response = self.request_as(
            self.admin,
            self.users['admin-user'],
            ids=f'{first.id},{second.id}',
        )
        self.assertEqual(multi_response.status_code, 403)
