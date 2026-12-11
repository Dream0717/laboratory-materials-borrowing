from datetime import date, timedelta
from types import SimpleNamespace
from unittest.mock import patch

from django.test import TestCase
from rest_framework.test import APIRequestFactory, force_authenticate

from labborrow.models import BorrowModel
from labborrow.views import BorrowViewSet
from staff.models import ListModel
from userprofile.models import Users


class ExtendRequestTests(TestCase):
    def setUp(self):
        self.openid = 'extend-test-tenant'
        self.staff = ListModel.objects.create(openid=self.openid, staff_name='borrower', staff_type='Sales')
        self.user = Users.objects.create(name='borrower', openid=self.openid, appid='extend-test-app', t_code='extend-test-session', ip='127.0.0.1', developer=False)
        self.borrow = BorrowModel.objects.create(material_id=1, barcode='B', product_name='相机', serial_no='S', borrower_name='borrower', borrower_staff_id=self.staff.id, due_date=date.today() + timedelta(days=3), status='borrowed', creater='borrower', openid=self.openid)

    def auth(self, method, data=None):
        request = APIRequestFactory().post('/labborrow/borrow/1/extend/', data or {})
        request.META['HTTP_OPERATOR'] = str(self.staff.id)
        force_authenticate(request, user=self.user, token=SimpleNamespace(openid=self.openid, name='borrower', appid='extend-test-app'))
        return request

    def test_extend_creates_pending_request_without_changing_due_date(self):
        response = BorrowViewSet.as_view({'post': 'extend_due'})(self.auth('post', {'days': 14}), pk=self.borrow.id)
        self.assertEqual(response.status_code, 200)
        self.borrow.refresh_from_db()
        self.assertEqual(self.borrow.extend_request_status, 'pending')
        self.assertEqual(self.borrow.extend_requested_days, 14)
        self.assertEqual(self.borrow.due_date, date.today() + timedelta(days=3))

    def test_reminder_command_sends_at_most_one_email_per_borrow_per_day(self):
        from django.core.management import call_command

        self.staff.email = 'borrower@example.com'
        self.staff.save(update_fields=['email'])
        self.borrow.due_date = date.today() + timedelta(days=2)
        self.borrow.status = 'borrowed'
        self.borrow.save(update_fields=['due_date', 'status'])

        with patch('labborrow.management.commands.send_due_reminders.send_smtp_mail', return_value=1) as mocked:
            call_command('send_due_reminders', stdout=None)
            call_command('send_due_reminders', stdout=None)

        self.assertEqual(mocked.call_count, 1)
        kwargs = mocked.call_args.kwargs
        self.assertEqual(kwargs['recipient_list'], ['borrower@example.com'])
        self.assertEqual(kwargs['mail_type'], 'due_reminder')
        self.borrow.refresh_from_db()
        self.assertEqual(self.borrow.due_reminder_last_sent, date.today())

    def test_overdue_reminder_sent_each_day_within_three_days(self):
        from django.core.management import call_command

        self.staff.email = 'borrower@example.com'
        self.staff.save(update_fields=['email'])
        self.borrow.due_date = date.today() - timedelta(days=2)
        self.borrow.status = 'borrowed'
        self.borrow.due_reminder_last_sent = None
        self.borrow.save(update_fields=['due_date', 'status', 'due_reminder_last_sent'])

        with patch('labborrow.management.commands.send_due_reminders.send_smtp_mail', return_value=1) as mocked:
            call_command('send_due_reminders', stdout=None)

        self.assertEqual(mocked.call_count, 1)
        kwargs = mocked.call_args.kwargs
        self.assertEqual(kwargs['mail_type'], 'overdue_reminder')
        self.assertIn('已逾期2天', kwargs['message'])
        self.assertIn('当天晚上到期', kwargs['message'])
