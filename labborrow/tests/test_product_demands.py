from types import SimpleNamespace

from django.test import TestCase
from rest_framework.test import APIRequestFactory, force_authenticate

from labborrow.models import ProductDemandModel
from labborrow.views import ProductDemandReviewView, ProductDemandView
from staff.models import ListModel
from userprofile.models import Users


class ProductDemandWorkflowTests(TestCase):
    def setUp(self):
        self.openid = 'product-demand-tenant'
        self.staff_by_role = {}
        for role, username in (
            ('Sales', 'sales-user'),
            ('Technical', 'tech-user'),
            ('Admin', 'admin-user'),
            ('Master', 'system-user'),
        ):
            self.staff_by_role[role] = ListModel.objects.create(
                openid=self.openid,
                staff_name=username,
                real_name=username,
                staff_type=role,
            )
        self.user = Users.objects.create(
            name='product-demand-test',
            openid=self.openid,
            appid='product-demand-test-app',
            t_code='product-demand-test-session',
            ip='127.0.0.1',
            developer=False,
        )
        self.factory = APIRequestFactory()

    def request_as(self, role, method, path, view, data=None, **view_kwargs):
        staff = self.staff_by_role[role]
        request = getattr(self.factory, method)(path, data=data, format='json')
        request.META['HTTP_OPERATOR'] = str(staff.id)
        force_authenticate(
            request,
            user=self.user,
            token=SimpleNamespace(openid=self.openid, name=staff.staff_name, appid='product-demand-test-app'),
        )
        return view(request, **view_kwargs)

    def test_member_can_submit_multiple_items_to_admin(self):
        response = self.request_as('Sales', 'post', '/labborrow/product-demands/', ProductDemandView.as_view(), {
            'items': [
                {'product_name': '显微镜', 'purpose': '观察样品', 'price': '1250.50', 'product_link': 'https://example.com/microscope'},
                {'product_name': '支架', 'purpose': '固定相机', 'price': '', 'product_link': ''},
            ],
        })

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['count'], 2)
        self.assertEqual(ProductDemandModel.objects.filter(recipient_role='Admin').count(), 2)
        first = ProductDemandModel.objects.get(product_name='显微镜')
        self.assertEqual(str(first.price), '1250.50')
        self.assertEqual(first.submitter_role, 'Sales')

    def test_admin_reviews_each_member_item_independently(self):
        submitted = self.request_as('Sales', 'post', '/labborrow/product-demands/', ProductDemandView.as_view(), {
            'items': [
                {'product_name': 'A', 'purpose': '用途A'},
                {'product_name': 'B', 'purpose': '用途B'},
            ],
        })
        first_id, second_id = submitted.data['ids']
        listing = self.request_as('Admin', 'get', '/labborrow/product-demands/', ProductDemandView.as_view())
        self.assertEqual(sum(row['is_incoming'] for row in listing.data['results']), 2)

        reviewed = self.request_as(
            'Admin', 'post', f'/labborrow/product-demands/{first_id}/review/',
            ProductDemandReviewView.as_view(), {'action': 'purchased'}, pk=first_id,
        )
        self.assertEqual(reviewed.status_code, 200)
        self.assertEqual(ProductDemandModel.objects.get(id=first_id).status, ProductDemandModel.STATUS_PURCHASED)
        self.assertEqual(ProductDemandModel.objects.get(id=second_id).status, ProductDemandModel.STATUS_PENDING)

    def test_admin_submissions_are_routed_to_system_for_independent_review(self):
        submitted = self.request_as('Admin', 'post', '/labborrow/product-demands/', ProductDemandView.as_view(), {
            'items': [{'product_name': '传感器', 'purpose': '温度采集'}],
        })
        demand_id = submitted.data['ids'][0]
        self.assertEqual(ProductDemandModel.objects.get(id=demand_id).recipient_role, 'Master')
        listing = self.request_as('Master', 'get', '/labborrow/product-demands/', ProductDemandView.as_view())
        self.assertEqual(listing.data['count'], 1)
        result = self.request_as(
            'Master', 'post', f'/labborrow/product-demands/{demand_id}/review/',
            ProductDemandReviewView.as_view(), {'action': 'rejected', 'remark': '暂无预算'}, pk=demand_id,
        )
        self.assertEqual(result.status_code, 200)
        self.assertEqual(ProductDemandModel.objects.get(id=demand_id).review_remark, '暂无预算')

    def test_wrong_role_cannot_review_request(self):
        submitted = self.request_as('Sales', 'post', '/labborrow/product-demands/', ProductDemandView.as_view(), {
            'items': [{'product_name': '设备', 'purpose': '检测'}],
        })
        demand_id = submitted.data['ids'][0]
        response = self.request_as(
            'Master', 'post', f'/labborrow/product-demands/{demand_id}/review/',
            ProductDemandReviewView.as_view(), {'action': 'purchased'}, pk=demand_id,
        )
        self.assertGreaterEqual(response.data.get('status_code', response.status_code), 400)
        self.assertEqual(ProductDemandModel.objects.get(id=demand_id).status, ProductDemandModel.STATUS_PENDING)

    def test_invalid_batch_creates_no_partial_rows(self):
        response = self.request_as('Sales', 'post', '/labborrow/product-demands/', ProductDemandView.as_view(), {
            'items': [
                {'product_name': '有效项', 'purpose': '用途'},
                {'product_name': '', 'purpose': '缺少名称'},
            ],
        })
        self.assertGreaterEqual(response.data.get('status_code', response.status_code), 400)
        self.assertEqual(ProductDemandModel.objects.count(), 0)
