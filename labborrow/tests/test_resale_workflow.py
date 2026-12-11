from types import SimpleNamespace
from django.test import TestCase
from django.core.files.uploadedfile import SimpleUploadedFile
from rest_framework.test import APIRequestFactory, force_authenticate
from labborrow.models import MaterialModel, ResaleModel
from labborrow.views import ResaleView
from staff.models import ListModel
from userprofile.models import Users


class ResaleWorkflowTests(TestCase):
    def setUp(self):
        self.openid = 'resale-test-tenant'
        self.staff = ListModel.objects.create(openid=self.openid, staff_name='user', staff_type='Sales')
        self.user = Users.objects.create(name='user', openid=self.openid, appid='resale-app', t_code='resale-session', ip='127.0.0.1', developer=False)
        self.material = MaterialModel.objects.create(openid=self.openid, product_type='相机', product_name='测试相机', serial_no='S1', barcode='B1', creater='user')

    def test_resale_requires_attachment_and_marks_material_pending(self):
        request = APIRequestFactory().post('/labborrow/resale/', {
            'material_id': self.material.id,
            'customer_name': 'Test Customer',
            'attachments': SimpleUploadedFile(
                'proof.pdf', b'%PDF', content_type='application/pdf'
            ),
        }, format='multipart')
        request.META['HTTP_OPERATOR'] = str(self.staff.id)
        force_authenticate(request, user=self.user, token=SimpleNamespace(openid=self.openid, name='user', appid='resale-app'))
        response = ResaleView.as_view()(request)
        self.assertEqual(response.status_code, 200)
        self.material.refresh_from_db()
        self.assertEqual(self.material.status, 'pending_resale')
        self.assertEqual(ResaleModel.objects.count(), 1)
