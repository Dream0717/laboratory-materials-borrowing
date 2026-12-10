from django.test import TestCase
from rest_framework.test import APIClient

from labborrow.models import BorrowModel, MaterialModel
from staff.models import ListModel
from staff.roles import MASTER


class PublicInventoryTests(TestCase):
    def setUp(self):
        self.openid = 'public-inventory-tenant'
        ListModel.objects.create(
            openid=self.openid,
            staff_name='master',
            staff_type=MASTER,
        )
        self.material = MaterialModel.objects.create(
            product_type='测试类型',
            product_name='测试物料',
            serial_no='SN-001',
            barcode='SECRET-BARCODE',
            creater='master',
            openid=self.openid,
        )
        self.client = APIClient()

    def test_anonymous_user_can_query_inventory_without_barcode(self):
        response = self.client.get('/labborrow/material/product_overview/')

        self.assertEqual(response.status_code, 200)
        self.assertIn('groups', response.data, response.data)
        self.assertEqual(response.data['count'], 1)
        self.assertEqual(response.data['groups'][0]['items'][0]['serial_no'], 'SN-001')
        self.assertEqual(response.data['groups'][0]['items'][0]['barcode'], '')

    def test_anonymous_user_cannot_create_a_borrow_request(self):
        response = self.client.post('/labborrow/borrow/', {
            'material_id': self.material.id,
            'borrower_name': 'visitor',
        }, format='json')

        self.assertGreaterEqual(response.data.get('status_code', response.status_code), 400)
        self.assertEqual(BorrowModel.objects.count(), 0)

    def test_anonymous_user_cannot_access_other_labborrow_endpoints(self):
        responses = (
            self.client.get('/labborrow/material/'),
            self.client.get('/labborrow/todo/'),
            self.client.post('/labborrow/suggestion/', {'content': 'visitor request'}, format='json'),
        )

        for response in responses:
            with self.subTest(response=response):
                self.assertGreaterEqual(response.data.get('status_code', response.status_code), 400)
