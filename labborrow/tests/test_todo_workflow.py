from types import SimpleNamespace

from django.core.files.uploadedfile import SimpleUploadedFile
from django.core.files.storage import default_storage
from django.test import TestCase
from rest_framework.test import APIRequestFactory, force_authenticate

from labborrow.models import SuggestionTodoModel
from labborrow.views import SuggestionView, TodoCompleteView, TodoView
from staff.models import ListModel
from userprofile.models import Users


class TodoWorkflowTests(TestCase):
    def setUp(self):
        self.openid = 'todo-test-tenant'
        self.staff = ListModel.objects.create(
            openid=self.openid,
            staff_name='admin',
            real_name='管理员',
            staff_type='Admin',
        )
        self.user = Users.objects.create(
            name='admin',
            openid=self.openid,
            appid='todo-test-app',
            t_code='todo-test-session',
            ip='127.0.0.1',
            developer=False,
        )
        self.factory = APIRequestFactory()
        self.uploaded_files = []

    def tearDown(self):
        for name in self.uploaded_files:
            default_storage.delete(name)

    def make_request(self, method, path, view, data=None, **view_kwargs):
        request = getattr(self.factory, method)(path, data=data, format='multipart' if method == 'post' and isinstance(data, dict) else 'json')
        request.META['HTTP_OPERATOR'] = str(self.staff.id)
        force_authenticate(
            request,
            user=self.user,
            token=SimpleNamespace(openid=self.openid, name='admin', appid='todo-test-app'),
        )
        return view(request, **view_kwargs)

    def test_getting_pending_todos_does_not_mark_them_done(self):
        todo = SuggestionTodoModel.objects.create(openid=self.openid, content='待处理事项')

        response = self.make_request('get', '/labborrow/todo/', TodoView.as_view())

        todo.refresh_from_db()
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['results'][0]['status'], SuggestionTodoModel.STATUS_PENDING)
        self.assertEqual(todo.status, SuggestionTodoModel.STATUS_PENDING)
        self.assertIsNone(todo.handled_time)

    def test_explicit_complete_action_marks_a_pending_todo_done(self):
        todo = SuggestionTodoModel.objects.create(openid=self.openid, content='办理后完成')

        response = self.make_request(
            'post', f'/labborrow/todo/{todo.id}/complete/',
            TodoCompleteView.as_view(), {'remark': '已核实'}, pk=todo.id,
        )

        todo.refresh_from_db()
        self.assertEqual(response.status_code, 200)
        self.assertEqual(todo.status, SuggestionTodoModel.STATUS_DONE)
        self.assertEqual(todo.handled_by, '管理员')
        self.assertEqual(todo.handle_remark, '已核实')

    def test_suggestion_attachment_is_saved_and_listed(self):
        upload = SimpleUploadedFile('details.txt', b'additional details', content_type='text/plain')

        response = self.make_request(
            'post', '/labborrow/suggestion/', SuggestionView.as_view(),
            {'content': '需要补充处理', 'attachment': upload},
        )

        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.data['attachment'])
        todo = SuggestionTodoModel.objects.get(id=response.data['id'])
        self.uploaded_files.append(todo.attachment.name)
        self.assertTrue(todo.attachment.name.rsplit('/', 1)[-1].startswith('details'))
        listing = self.make_request('get', '/labborrow/suggestion/', SuggestionView.as_view())
        self.assertTrue(listing.data['results'][0]['attachment_name'].startswith('details'))
