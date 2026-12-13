import os
import shutil
import tempfile
from datetime import date, timedelta
from types import SimpleNamespace

from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from rest_framework.test import APIRequestFactory, force_authenticate

from labborrow.models import BorrowModel
from labborrow.views import BorrowViewSet, DepositUploadView
from staff.models import ListModel
from userprofile.models import Users


class DepositScreenshotTests(TestCase):
    def setUp(self):
        self.openid = 'deposit-upload-test'
        self.staff = ListModel.objects.create(
            openid=self.openid,
            staff_name='borrower',
            staff_type='Sales',
        )
        self.user = Users.objects.create(
            name='borrower',
            openid=self.openid,
            appid='deposit-upload-test-app',
            t_code='deposit-upload-test-session',
            ip='127.0.0.1',
            developer=False,
        )
        self.factory = APIRequestFactory()

    def authenticate(self, request):
        request.META['HTTP_OPERATOR'] = str(self.staff.id)
        force_authenticate(
            request,
            user=self.user,
            token=SimpleNamespace(openid=self.openid, name='borrower', appid='deposit-upload-test-app'),
        )
        return request

    def test_uploaded_screenshot_is_kept_when_ocr_finds_no_payment_data(self):
        media_root = tempfile.mkdtemp(prefix='lab-deposit-test-')
        self.addCleanup(shutil.rmtree, media_root, ignore_errors=True)
        with override_settings(MEDIA_ROOT=media_root):
            upload = SimpleUploadedFile('payment.png', b'not-an-ocr-readable-image', content_type='image/png')
            request = self.authenticate(self.factory.post(
                '/labborrow/deposit/upload/', {'file': upload}, format='multipart'
            ))

            response = DepositUploadView.as_view()(request)

            self.assertEqual(response.status_code, 200)
            self.assertTrue(response.data['path'])
            self.assertEqual(response.data['ocr']['status'], 'no_data')
            self.assertEqual(response.data['ocr']['recognized_fields'], 0)
            self.assertTrue(os.path.isfile(os.path.join(media_root, response.data['path'])))

    def test_submit_accepts_uploaded_screenshot_without_ocr_fields(self):
        borrow = BorrowModel.objects.create(
            material_id=17,
            barcode='DEPOSIT-TEST',
            product_name='Test equipment',
            serial_no='TEST-17',
            borrower_name='borrower',
            borrower_staff_id=self.staff.id,
            due_date=date.today() + timedelta(days=7),
            deposit_screenshot=f'{self.openid}/lab_deposit/payment.png',
            creater='borrower',
            openid=self.openid,
        )
        request = self.authenticate(self.factory.post(
            f'/labborrow/borrow/{borrow.id}/submit_deposit/',
            {'deposit_confirmed': True, 'deposit_screenshot': borrow.deposit_screenshot},
            format='json',
        ))

        response = BorrowViewSet.as_view({'post': 'submit_deposit'})(request, pk=borrow.id)

        self.assertEqual(response.status_code, 200)
        borrow.refresh_from_db()
        self.assertEqual(borrow.deposit_screenshot, f'{self.openid}/lab_deposit/payment.png')
        self.assertEqual(borrow.status, 'pending_approve')
