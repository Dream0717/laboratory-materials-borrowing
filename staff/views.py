from rest_framework import viewsets
from .models import ListModel, TypeListModel
from . import serializers
from utils.page import MyPageNumberPagination
from rest_framework.filters import OrderingFilter
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.response import Response
from .filter import Filter, TypeFilter
from rest_framework.exceptions import APIException
from .serializers import FileRenderSerializer
from django.http import StreamingHttpResponse
from .files import FileRenderCN, FileRenderEN
from rest_framework.settings import api_settings


class APIViewSet(viewsets.ModelViewSet):
    """
        retrieve:
            Response a data list（get）

        list:
            Response a data list（all）

        create:
            Create a data line（post）

        delete:
            Delete a data line（delete)

        partial_update:
            Partial_update a data（patch：partial_update）

        update:
            Update a data（put：update）
    """
    pagination_class = MyPageNumberPagination
    filter_backends = [DjangoFilterBackend, OrderingFilter, ]
    ordering_fields = ['id', "create_time", "update_time", ]
    filter_class = Filter

    def list(self, request, *args, **kwargs):
        return super().list(request, *args, **kwargs)

    def get_project(self):
        try:
            id = self.kwargs.get('pk')
            return id
        except:
            return None

    def get_queryset(self):
        from .apply_views import actor_staff
        from .roles import can_manage_staff

        id = self.get_project()
        if not self.request.user:
            return ListModel.objects.none()
        qs = ListModel.objects.filter(openid=self.request.auth.openid, is_delete=False)
        if id is not None:
            qs = qs.filter(id=id)
        actor = actor_staff(self.request)
        if not actor:
            return ListModel.objects.none()
        # 仅可见下级账号（不含同级/上级/本人）
        visible_ids = [
            row.id for row in qs
            if can_manage_staff(actor.staff_type, row.staff_type)
        ]
        return qs.filter(id__in=visible_ids)

    def get_serializer_class(self):
        if self.action in ['list', 'retrieve', 'destroy']:
            return serializers.StaffGetSerializer
        elif self.action in ['create']:
            return serializers.StaffPostSerializer
        elif self.action in ['update']:
            return serializers.StaffUpdateSerializer
        elif self.action in ['partial_update']:
            return serializers.StaffPartialUpdateSerializer
        else:
            return self.http_method_not_allowed(request=self.request)

    def create(self, request, *args, **kwargs):
        from django.contrib.auth.models import User
        from .apply_views import actor_staff
        from .roles import ADMIN, MASTER, can_create_role, normalize_role, role_label

        data = self.request.data.copy() if hasattr(self.request.data, 'copy') else dict(self.request.data)
        data['openid'] = self.request.auth.openid
        staff_name = str(data.get('staff_name') or '').strip()
        real_name = str(data.get('real_name') or '').strip()
        email = str(data.get('email') or '').strip()
        staff_type = normalize_role(data.get('staff_type') or '')
        if not staff_name:
            raise APIException({"detail": "请输入 HikLink 账号"})
        if not real_name:
            raise APIException({"detail": "请输入姓名"})
        if not email:
            raise APIException({"detail": "请输入邮箱"})
        from django.core.validators import validate_email
        try:
            validate_email(email)
        except Exception:
            raise APIException({"detail": "请输入有效邮箱"})
        if not staff_type:
            raise APIException({"detail": "请选择员工类型"})
        actor = actor_staff(request)
        actor_role = normalize_role(actor.staff_type) if actor else ''
        if not can_create_role(actor_role, staff_type):
            raise APIException({"detail": "当前角色无权创建该类型账号（%s）" % role_label(staff_type)})
        if staff_type == MASTER:
            raise APIException({"detail": "不能创建总管账号"})
        data['staff_name'] = staff_name
        data['real_name'] = real_name
        data['email'] = email
        data['staff_type'] = staff_type
        data.pop('check_code', None)
        if ListModel.objects.filter(openid=data['openid'], staff_name=staff_name, is_delete=False).exists():
            raise APIException({"detail": "数据已存在"})
        from django.db import transaction
        from .account_sync import ensure_login_user
        pwd = str(data.get('password') or '')
        if not pwd:
            raise APIException({"detail": "请设置登录密码"})
        with transaction.atomic():
            serializer = self.get_serializer(data=data)
            serializer.is_valid(raise_exception=True)
            serializer.save()
            ensure_login_user(staff_name, pwd, data['openid'], developer=False)
        headers = self.get_success_headers(serializer.data)
        result = dict(serializer.data)
        result['init_password'] = pwd
        return Response(result, status=200, headers=headers)

    def update(self, request, pk):
        qs = self.get_object()
        if qs.openid != self.request.auth.openid:
            raise APIException({"detail": "不能修改不属于你的数据"})
        from .apply_views import actor_staff
        from .roles import can_manage_staff
        actor = actor_staff(request)
        data = request.data
        # 锁定/解锁：仅下级
        if 'is_lock' in data:
            if not actor or actor.id == qs.id:
                raise APIException({"detail": "不能锁定自己的账号"})
            if not can_manage_staff(actor.staff_type, qs.staff_type):
                raise APIException({"detail": "只能锁定/解锁下级账号"})
            qs.is_lock = bool(data.get('is_lock'))
            qs.save(update_fields=['is_lock', 'update_time'])
            from django.contrib.auth.models import User
            from userprofile.models import Users
            if qs.is_lock:
                User.objects.filter(username=qs.staff_name).update(is_active=False)
            else:
                User.objects.filter(username=qs.staff_name).update(is_active=True)
                Users.objects.filter(name=qs.staff_name, openid=qs.openid).update(is_delete=False)
            return Response({
                'detail': 'success',
                'id': qs.id,
                'is_lock': qs.is_lock,
                'staff_name': qs.staff_name,
            }, status=200)
        serializer = self.get_serializer(qs, data=data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        headers = self.get_success_headers(serializer.data)
        return Response(serializer.data, status=200, headers=headers)

    def partial_update(self, request, pk):
        return self.update(request, pk)

    def destroy(self, request, pk):
        qs = self.get_object()
        if qs.openid != self.request.auth.openid:
            raise APIException({"detail": "不能删除不属于你的数据"})
        from .account_sync import soft_delete_staff
        from .apply_views import actor_staff
        from .roles import MASTER, can_manage_staff, normalize_role
        actor = actor_staff(request)
        if not actor:
            raise APIException({"detail": "未找到当前操作人"})
        if actor.id == qs.id:
            raise APIException({"detail": "不能删除当前登录账号"})
        if normalize_role(qs.staff_type) == MASTER:
            raise APIException({"detail": "不能删除总管账号"})
        if not can_manage_staff(actor.staff_type, qs.staff_type):
            raise APIException({"detail": "只能删除下级账号"})
        try:
            soft_delete_staff(qs)
        except ValueError as e:
            raise APIException({"detail": str(e)})
        return Response({"detail": "success", "id": qs.id, "staff_name": qs.staff_name}, status=200)


class TypeAPIViewSet(viewsets.ModelViewSet):
    """
        list:
            Response a data list（all）
    """
    pagination_class = MyPageNumberPagination
    filter_backends = [DjangoFilterBackend, OrderingFilter, ]
    ordering_fields = ['id', "create_time", "update_time", ]
    filter_class = TypeFilter

    def get_queryset(self):
        if self.request.user:
            return TypeListModel.objects.filter(openid='init_data')
        else:
            return TypeListModel.objects.none()

    def list(self, request, *args, **kwargs):
        from .apply_views import actor_staff
        from .roles import (
            ADMIN, MASTER, MASTER_CAN_CREATE, ADMIN_CAN_CREATE, role_label, normalize_role
        )
        actor = actor_staff(request)
        role = normalize_role(actor.staff_type) if actor else ''
        if role == MASTER:
            allow = set(MASTER_CAN_CREATE)
        elif role == ADMIN:
            allow = set(ADMIN_CAN_CREATE)
        else:
            allow = set()
        # 查询参数 all=1 时返回全部类型（仅展示）
        if str(request.GET.get('all') or '') in ('1', 'true'):
            allow = {MASTER, ADMIN, 'Sales', 'Technical'}
        qs = self.filter_queryset(self.get_queryset())
        rows = []
        for o in qs:
            code = normalize_role(o.staff_type)
            if code not in allow and str(request.GET.get('all') or '') not in ('1', 'true'):
                continue
            rows.append({
                'id': o.id,
                'staff_type': code,
                'staff_type_label': role_label(code),
                'creater': o.creater,
                'create_time': o.create_time.strftime('%Y-%m-%d %H:%M:%S') if o.create_time else '',
                'update_time': o.update_time.strftime('%Y-%m-%d %H:%M:%S') if o.update_time else '',
            })
        return Response({'results': rows, 'count': len(rows)}, status=200)

    def get_serializer_class(self):
        if self.action in ['list']:
            return serializers.StaffTypeGetSerializer
        else:
            return self.http_method_not_allowed(request=self.request)


class FileDownloadView(viewsets.ModelViewSet):
    renderer_classes = (FileRenderCN,) + tuple(api_settings.DEFAULT_RENDERER_CLASSES)
    filter_backends = [DjangoFilterBackend, OrderingFilter, ]
    ordering_fields = ['id', "create_time", "update_time", ]
    filter_class = Filter

    def get_project(self):
        try:
            id = self.kwargs.get('pk')
            return id
        except:
            return None

    def get_queryset(self):
        from .apply_views import actor_staff
        from .roles import can_manage_staff

        id = self.get_project()
        if not self.request.user:
            return ListModel.objects.none()
        qs = ListModel.objects.filter(openid=self.request.auth.openid, is_delete=False)
        if id is not None:
            qs = qs.filter(id=id)
        actor = actor_staff(self.request)
        if not actor:
            return ListModel.objects.none()
        visible_ids = [
            row.id for row in qs
            if can_manage_staff(actor.staff_type, row.staff_type)
        ]
        return qs.filter(id__in=visible_ids)

    def get_serializer_class(self):
        if self.action in ['list']:
            return serializers.FileRenderSerializer
        else:
            return self.http_method_not_allowed(request=self.request)

    def get_lang(self, data):
        lang = self.request.META.get('HTTP_LANGUAGE')
        if lang:
            if lang == 'zh-hans':
                return FileRenderCN().render(data)
            else:
                return FileRenderEN().render(data)
        else:
            return FileRenderEN().render(data)

    def list(self, request, *args, **kwargs):
        from datetime import datetime
        dt = datetime.now()
        data = (
            FileRenderSerializer(instance).data
            for instance in self.filter_queryset(self.get_queryset())
        )
        renderer = self.get_lang(data)
        response = StreamingHttpResponse(
            renderer,
            content_type="text/csv"
        )
        response['Content-Disposition'] = "attachment; filename='staff_{}.csv'".format(
            str(dt.strftime('%Y%m%d%H%M%S%f')))
        return response
