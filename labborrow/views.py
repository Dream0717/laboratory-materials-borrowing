import os
import uuid
from datetime import datetime, timedelta
from decimal import Decimal

from django.conf import settings
from django.db import transaction
from django.db.models import Q
from django.utils import timezone
from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import APIException
from rest_framework.filters import OrderingFilter
from rest_framework.response import Response
from rest_framework.views import APIView
from django.http import FileResponse
from django_filters.rest_framework import DjangoFilterBackend

from utils.page import MyPageNumberPagination
from .filter import MaterialFilter, BorrowFilter
from .models import MaterialModel, BorrowModel, SuggestionTodoModel, ResaleModel
from .serializers import MaterialSerializer, BorrowSerializer, ResaleSerializer


def build_barcode(product_type, product_name, serial_no):
    return f'{product_type}{product_name}{serial_no}'


def generate_unique_serial(openid, max_tries=80):
    """生成唯一序列号：2位大写字母 + 7位数字。"""
    import random
    import string
    for _ in range(max_tries):
        prefix = ''.join(random.choices(string.ascii_uppercase, k=2))
        digits = ''.join(random.choices(string.digits, k=7))
        serial = prefix + digits
        if not MaterialModel.objects.filter(openid=openid, serial_no=serial, is_delete=False).exists():
            return serial
    raise APIException({'detail': '无法生成唯一序列号，请重试'})


def request_is_manager(request):
    from staff.apply_views import actor_staff
    from staff.roles import is_manager_role
    actor = actor_staff(request)
    return bool(actor and is_manager_role(actor.staff_type))


def strip_barcode_fields(payload):
    """普通用户响应中隐藏条码。"""
    if isinstance(payload, list):
        return [strip_barcode_fields(x) for x in payload]
    if isinstance(payload, dict):
        data = dict(payload)
        if 'barcode' in data:
            data['barcode'] = ''
        if 'items' in data and isinstance(data['items'], list):
            data['items'] = strip_barcode_fields(data['items'])
        if 'results' in data and isinstance(data['results'], list):
            data['results'] = strip_barcode_fields(data['results'])
        if 'groups' in data and isinstance(data['groups'], list):
            data['groups'] = strip_barcode_fields(data['groups'])
        return data
    return payload


def find_material_by_barcode(openid, code):
    """支持原条码，以及中文条码经 encodeURIComponent 后的扫码结果。"""
    from urllib.parse import unquote
    code = (code or '').strip()
    if not code:
        return None
    qs = MaterialModel.objects.filter(openid=openid, is_delete=False)
    obj = qs.filter(barcode=code).first()
    if obj:
        return obj
    try:
        decoded = unquote(code)
    except Exception:
        decoded = code
    if decoded and decoded != code:
        obj = qs.filter(barcode=decoded).first()
        if obj:
            return obj
    # 兼容仅扫到序列号
    return qs.filter(serial_no=code).first()


LOCATION_OPTIONS = ('实验室', '虚拟库')
DEFAULT_DEPOSIT_RATIO = 0.4


def get_deposit_ratio(openid):
    from .models import LabSettingsModel
    obj = LabSettingsModel.objects.filter(openid=openid).first()
    if obj and obj.deposit_ratio is not None:
        return float(obj.deposit_ratio)
    return DEFAULT_DEPOSIT_RATIO


def calc_deposit(valuation, ratio=None):
    from decimal import Decimal
    r = Decimal(str(ratio if ratio is not None else DEFAULT_DEPOSIT_RATIO))
    return (Decimal(str(valuation or 0)) * r).quantize(Decimal('0.01'))


def operator_name(request):
    """返回当前操作人账号名（HikLink），不是 Operator 数字 ID。"""
    try:
        from staff.apply_views import actor_staff
        actor = actor_staff(request)
        if actor:
            return (actor.staff_name or actor.real_name or '').strip() or 'unknown'
    except Exception:
        pass
    name = getattr(request.auth, 'name', None) or getattr(request.auth, 'username', None)
    return str(name or '').strip() or 'unknown'


def operator_aliases(request):
    """可用于比对「是否改了借用人」的当前账号别名集合。"""
    names = set()
    try:
        from staff.apply_views import actor_staff
        actor = actor_staff(request)
        if actor:
            if actor.staff_name:
                names.add(str(actor.staff_name).strip())
            if actor.real_name:
                names.add(str(actor.real_name).strip())
    except Exception:
        pass
    auth_name = getattr(request.auth, 'name', None) or getattr(request.auth, 'username', None)
    if auth_name:
        names.add(str(auth_name).strip())
    return {n for n in names if n}


class MaterialViewSet(viewsets.ModelViewSet):
    pagination_class = MyPageNumberPagination
    filter_backends = [DjangoFilterBackend, OrderingFilter]
    ordering_fields = ['id', 'create_time', 'update_time', 'product_type', 'product_name']
    filter_class = MaterialFilter
    serializer_class = MaterialSerializer

    def get_queryset(self):
        if not self.request.user:
            return MaterialModel.objects.none()
        qs = MaterialModel.objects.filter(openid=self.request.auth.openid, is_delete=False)
        pk = self.kwargs.get('pk')
        if pk:
            qs = qs.filter(id=pk)
        search = self.request.GET.get('search')
        if search:
            qs = qs.filter(
                Q(barcode__icontains=search) |
                Q(product_name__icontains=search) |
                Q(product_type__icontains=search) |
                Q(serial_no__icontains=search)
            )
        return qs

    def create(self, request, *args, **kwargs):
        if not request_is_manager(request):
            raise APIException({'detail': '仅总管/管理员可新增物料'})
        data = request.data.copy()
        data['openid'] = request.auth.openid
        data['creater'] = data.get('creater') or operator_name(request)
        location = str(data.get('location') or '实验室').strip()
        if location not in LOCATION_OPTIONS:
            raise APIException({'detail': '存放位置仅可选：实验室、虚拟库'})
        data['location'] = location
        barcode = build_barcode(data.get('product_type', ''), data.get('product_name', ''), data.get('serial_no', ''))
        data['barcode'] = barcode
        valuation = data.get('valuation') or 0
        if data.get('deposit_amount') in (None, '', 0, '0'):
            data['deposit_amount'] = calc_deposit(valuation, get_deposit_ratio(data['openid']))
        if MaterialModel.objects.filter(openid=data['openid'], barcode=barcode, is_delete=False).exists():
            raise APIException({'detail': '该条码物料已存在'})
        serializer = self.get_serializer(data=data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=200)

    def update(self, request, *args, **kwargs):
        if not request_is_manager(request):
            raise APIException({'detail': '仅总管/管理员可修改物料'})
        qs = self.get_object()
        if qs.openid != request.auth.openid:
            raise APIException({'detail': '不能修改不属于你的数据'})
        data = request.data.copy()
        if any(k in data for k in ('product_type', 'product_name', 'serial_no')):
            product_type = data.get('product_type', qs.product_type)
            product_name = data.get('product_name', qs.product_name)
            serial_no = data.get('serial_no', qs.serial_no)
            barcode = build_barcode(product_type, product_name, serial_no)
            if MaterialModel.objects.filter(openid=qs.openid, barcode=barcode, is_delete=False).exclude(id=qs.id).exists():
                raise APIException({'detail': '该条码物料已存在'})
            data['barcode'] = barcode
        serializer = self.get_serializer(qs, data=data, partial=False)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=200)

    def partial_update(self, request, *args, **kwargs):
        if not request_is_manager(request):
            raise APIException({'detail': '仅总管/管理员可修改物料'})
        qs = self.get_object()
        if qs.openid != request.auth.openid:
            raise APIException({'detail': '不能部分修改不属于你的数据'})
        serializer = self.get_serializer(qs, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=200)

    def list(self, request, *args, **kwargs):
        response = super().list(request, *args, **kwargs)
        if not request_is_manager(request):
            response.data = strip_barcode_fields(response.data)
        return response

    def retrieve(self, request, *args, **kwargs):
        response = super().retrieve(request, *args, **kwargs)
        if not request_is_manager(request):
            response.data = strip_barcode_fields(response.data)
        return response

    def destroy(self, request, *args, **kwargs):
        from staff.apply_views import actor_staff
        from staff.roles import is_manager_role
        qs = self.get_object()
        if qs.openid != request.auth.openid:
            raise APIException({'detail': '不能删除不属于你的数据'})
        actor = actor_staff(request)
        if not actor or not is_manager_role(actor.staff_type):
            raise APIException({'detail': '仅总管和管理员可删除物料'})
        if qs.status in ('borrowed', 'pending_borrow'):
            raise APIException({'detail': '借用中或待借用的物料不能删除'})
        serial_no = qs.serial_no or ''
        product_name = qs.product_name or ''
        product_type = qs.product_type or ''
        qs.is_delete = True
        qs.save()
        return Response({
            'detail': '成功',
            'id': qs.id,
            'serial_no': serial_no,
            'product_name': product_name,
            'product_type': product_type,
        }, status=200)

    @action(detail=False, methods=['post'], url_path='batch_inbound')
    def batch_inbound(self, request):
        """批量入库建档：共用产品信息 + 多序列号；序列号可空自动生成。"""
        if not request_is_manager(request):
            raise APIException({'detail': '仅总管/管理员可批量入库'})
        items = request.data.get('items') or []
        if not items:
            raise APIException({'detail': '请至少提交一条物料'})
        openid = request.auth.openid
        creater = operator_name(request)
        batch_no = 'IN' + datetime.now().strftime('%Y%m%d%H%M%S')
        created = []
        used_serials = set()
        with transaction.atomic():
            for item in items:
                product_type = str(item.get('product_type', '')).strip()
                product_name = str(item.get('product_name', '')).strip()
                serial_no = str(item.get('serial_no', '')).strip()
                if not product_type or not product_name:
                    raise APIException({'detail': '产品类型与产品名称不能为空'})
                if not serial_no:
                    serial_no = generate_unique_serial(openid)
                    while serial_no in used_serials:
                        serial_no = generate_unique_serial(openid)
                if serial_no in used_serials:
                    raise APIException({'detail': f'序列号重复: {serial_no}'})
                used_serials.add(serial_no)
                if MaterialModel.objects.filter(openid=openid, serial_no=serial_no, is_delete=False).exists():
                    raise APIException({'detail': f'序列号已存在: {serial_no}'})
                barcode = build_barcode(product_type, product_name, serial_no)
                if MaterialModel.objects.filter(openid=openid, barcode=barcode, is_delete=False).exists():
                    raise APIException({'detail': f'条码已存在: {barcode}'})
                location = str(item.get('location') or '实验室').strip()
                if location not in LOCATION_OPTIONS:
                    raise APIException({'detail': '存放位置仅可选：实验室、虚拟库'})
                valuation = Decimal(str(item.get('valuation') or 0))
                if item.get('deposit_amount') in (None, '', 0, '0'):
                    deposit_amount = calc_deposit(valuation, get_deposit_ratio(openid))
                else:
                    deposit_amount = Decimal(str(item.get('deposit_amount')))
                obj = MaterialModel.objects.create(
                    openid=openid,
                    creater=creater,
                    product_type=product_type,
                    product_name=product_name,
                    serial_no=serial_no,
                    barcode=barcode,
                    status='in_stock',
                    valuation=valuation,
                    deposit_amount=deposit_amount,
                    location=location,
                    remark=str(item.get('remark') or ''),
                    batch_no=batch_no,
                )
                created.append(MaterialSerializer(obj).data)
        return Response({'batch_no': batch_no, 'count': len(created), 'results': created}, status=200)

    @action(detail=False, methods=['get'], url_path='by_barcode')
    def by_barcode(self, request):
        code = request.GET.get('barcode', '').strip()
        if not code:
            raise APIException({'detail': '请输入条码'})
        obj = find_material_by_barcode(request.auth.openid, code)
        if not obj:
            raise APIException({'detail': '未找到该条码物料'})
        data = MaterialSerializer(obj).data
        if not request_is_manager(request):
            data = strip_barcode_fields(data)
        return Response(data, status=200)

    @action(detail=False, methods=['get'], url_path='product_overview', throttle_classes=[])
    def product_overview(self, request):
        """产品信息总览：按类型筛选，按名称汇总，含明细。"""
        openid = getattr(request.auth, 'openid', None)
        if not openid:
            from staff.apply_views import get_master_openid
            openid = get_master_openid()
        if not openid:
            raise APIException({'detail': '系统尚未初始化总管账号'})
        qs = MaterialModel.objects.filter(openid=openid, is_delete=False)
        types = sorted(set(qs.values_list('product_type', flat=True)))
        product_type = (request.GET.get('product_type') or '').strip()
        if product_type:
            qs = qs.filter(product_type=product_type)
        keyword = (request.GET.get('q') or request.GET.get('keyword') or '').strip()
        if keyword:
            qs = qs.filter(
                Q(product_name__icontains=keyword) |
                Q(product_type__icontains=keyword) |
                Q(serial_no__icontains=keyword) |
                Q(barcode__icontains=keyword)
            )

        status_label = {
            'in_stock': '在实验室',
            'pending_borrow': '被借用',
            'borrowed': '被借用',
            'maintenance': '报损/维修',
        }
        groups_map = {}
        show_barcode = request_is_manager(request)
        for m in qs.order_by('product_type', 'product_name', 'serial_no'):
            key = (m.product_type, m.product_name)
            if key not in groups_map:
                groups_map[key] = {
                    'product_type': m.product_type,
                    'product_name': m.product_name,
                    'valuation': float(m.valuation or 0),
                    'total_qty': 0,
                    'onhand_qty': 0,
                    'damage_qty': 0,
                    'borrow_qty': 0,
                    'create_time': m.create_time,
                    'update_time': m.update_time,
                    'items': [],
                }
            g = groups_map[key]
            g['total_qty'] += 1
            if m.status == 'in_stock':
                g['onhand_qty'] += 1
            elif m.status == 'maintenance':
                g['damage_qty'] += 1
            elif m.status in ('borrowed', 'pending_borrow'):
                g['borrow_qty'] += 1
            if m.create_time and (not g['create_time'] or m.create_time < g['create_time']):
                g['create_time'] = m.create_time
            if m.update_time and (not g['update_time'] or m.update_time > g['update_time']):
                g['update_time'] = m.update_time
            g['items'].append({
                'id': m.id,
                'product_type': m.product_type,
                'product_name': m.product_name,
                'serial_no': m.serial_no,
                'barcode': m.barcode if show_barcode else '',
                'valuation': float(m.valuation or 0),
                'deposit_amount': float(m.deposit_amount or 0),
                'status': m.status,
                'status_label': status_label.get(m.status, m.status),
                'location': m.location,
                'create_time': m.create_time.strftime('%Y-%m-%d %H:%M:%S') if m.create_time else '',
                'update_time': m.update_time.strftime('%Y-%m-%d %H:%M:%S') if m.update_time else '',
            })

        groups = []
        for g in groups_map.values():
            g['create_time'] = g['create_time'].strftime('%Y-%m-%d %H:%M:%S') if g['create_time'] else ''
            g['update_time'] = g['update_time'].strftime('%Y-%m-%d %H:%M:%S') if g['update_time'] else ''
            groups.append(g)

        return Response({
            'types': types,
            'product_type': product_type,
            'groups': groups,
            'count': len(groups),
            'results': groups,
            'next': None,
            'previous': None,
        }, status=200)

    @action(detail=False, methods=['get'], url_path='options')
    def field_options(self, request):
        """新增/入库时类型、产品名称下拉选项。"""
        qs = MaterialModel.objects.filter(openid=request.auth.openid, is_delete=False)
        types = sorted({t for t in qs.values_list('product_type', flat=True) if t})
        names = sorted({n for n in qs.values_list('product_name', flat=True) if n})
        names_by_type = {}
        for t, n in qs.values_list('product_type', 'product_name').distinct():
            if not t or not n:
                continue
            names_by_type.setdefault(t, [])
            if n not in names_by_type[t]:
                names_by_type[t].append(n)
        for t in names_by_type:
            names_by_type[t] = sorted(names_by_type[t])
        return Response({
            'types': types,
            'names': names,
            'names_by_type': names_by_type,
            'locations': list(LOCATION_OPTIONS),
        }, status=200)

    @action(detail=False, methods=['post'], url_path='update_group_valuation')
    def update_group_valuation(self, request):
        """按类型+产品名批量改面价（一类一起改），可选同步押金。"""
        from staff.apply_views import actor_staff
        from staff.roles import is_manager_role
        actor = actor_staff(request)
        if not actor or not is_manager_role(actor.staff_type):
            raise APIException({'detail': '仅总管/管理员可修改面价'})
        product_type = str(request.data.get('product_type') or '').strip()
        product_name = str(request.data.get('product_name') or '').strip()
        if not product_type or not product_name:
            raise APIException({'detail': '请指定产品类型与产品名称'})
        try:
            valuation = Decimal(str(request.data.get('valuation')))
        except Exception:
            raise APIException({'detail': '面价无效'})
        if valuation < 0:
            raise APIException({'detail': '面价不能为负'})
        update_deposit = str(request.data.get('update_deposit') or '1').lower() in ('1', 'true', 'yes')
        openid = request.auth.openid
        ratio = get_deposit_ratio(openid)
        qs = MaterialModel.objects.filter(
            openid=openid,
            product_type=product_type,
            product_name=product_name,
            is_delete=False,
        )
        updated = 0
        with transaction.atomic():
            for m in qs:
                m.valuation = valuation
                fields = ['valuation', 'update_time']
                if update_deposit:
                    m.deposit_amount = calc_deposit(valuation, ratio)
                    fields.append('deposit_amount')
                m.save(update_fields=fields)
                updated += 1
        return Response({
            'detail': '已更新该产品面价',
            'updated': updated,
            'valuation': float(valuation),
            'deposit_ratio_percent': round(ratio * 100, 2),
        }, status=200)


class BorrowViewSet(viewsets.ModelViewSet):
    pagination_class = MyPageNumberPagination
    filter_backends = [DjangoFilterBackend, OrderingFilter]
    ordering_fields = ['id', 'create_time', 'update_time', 'due_date']
    filter_class = BorrowFilter
    serializer_class = BorrowSerializer

    def get_queryset(self):
        from staff.apply_views import actor_staff
        if not self.request.user:
            return BorrowModel.objects.none()
        qs = BorrowModel.objects.filter(openid=self.request.auth.openid, is_delete=False)
        pk = self.kwargs.get('pk')
        if pk:
            qs = qs.filter(id=pk)
        mine = self.request.GET.get('mine')
        actor = actor_staff(self.request)
        # 非管理员强制只看自己的；管理员可通过 mine=1 筛选自己的
        if not request_is_manager(self.request) or mine in ('1', 'true', 'True'):
            from django.db.models import Q
            staff_id = actor.id if actor else int(self.request.META.get('HTTP_OPERATOR') or 0)
            aliases = operator_aliases(self.request)
            q = Q()
            if staff_id:
                q |= Q(borrower_staff_id=staff_id)
            if aliases:
                q |= Q(borrower_name__in=list(aliases))
            if staff_id or aliases:
                qs = qs.filter(q)
            else:
                qs = qs.none()
        status = self.request.GET.get('status')
        if status == 'extend_pending':
            qs = qs.filter(status='borrowed', extend_request_status='pending')
        elif status:
            qs = qs.filter(status=status)
        return qs

    def list(self, request, *args, **kwargs):
        response = super().list(request, *args, **kwargs)
        if not request_is_manager(request):
            response.data = strip_barcode_fields(response.data)
        return response

    def retrieve(self, request, *args, **kwargs):
        response = super().retrieve(request, *args, **kwargs)
        if not request_is_manager(request):
            response.data = strip_barcode_fields(response.data)
        return response

    def _parse_borrow_form(self, request):
        """解析借用申请表单字段。"""
        due_date = request.data.get('due_date')
        start_date = request.data.get('start_date') or None
        if not due_date:
            raise APIException({'detail': '请选择归还/使用结束日期'})
        borrow_matter = str(request.data.get('borrow_matter') or '').strip()
        use_org = str(request.data.get('use_org') or '').strip()
        usage_purpose = str(request.data.get('usage_purpose') or '').strip()
        equipment_demand = str(request.data.get('equipment_demand') or '').strip()
        responsible_person = str(request.data.get('responsible_person') or '').strip()
        if not borrow_matter:
            raise APIException({'detail': '请填写借用事宜'})
        if not use_org:
            raise APIException({'detail': '请填写使用单位'})
        if not usage_purpose:
            raise APIException({'detail': '请填写用途'})
        if not responsible_person:
            raise APIException({'detail': '请填写责任人'})
        login_name = operator_name(request)
        aliases = {a.lower() for a in (operator_aliases(request) or {login_name}) if a}
        borrower = str(request.data.get('borrower_name') or login_name).strip() or login_name
        borrower_changed = borrower.lower() not in aliases
        return {
            'due_date': due_date,
            'start_date': start_date,
            'borrow_matter': borrow_matter,
            'use_org': use_org,
            'usage_purpose': usage_purpose,
            'equipment_demand': equipment_demand,
            'responsible_person': responsible_person,
            'borrower_name': borrower,
            'borrower_changed': borrower_changed,
            'login_name': login_name,
        }

    def _create_one_borrow(self, openid, material, form, staff_id, apply_group_id=''):
        material.status = 'pending_borrow'
        material.save(update_fields=['status', 'update_time'])
        return BorrowModel.objects.create(
            openid=openid,
            material_id=material.id,
            barcode=material.barcode,
            product_type=material.product_type,
            product_name=material.product_name,
            serial_no=material.serial_no,
            borrow_matter=form['borrow_matter'],
            use_org=form['use_org'],
            start_date=form['start_date'] or None,
            usage_purpose=form['usage_purpose'],
            equipment_demand=form['equipment_demand'] or material.product_name,
            responsible_person=form['responsible_person'],
            borrower_name=form['borrower_name'],
            borrower_staff_id=staff_id,
            borrower_changed=form['borrower_changed'],
            apply_group_id=apply_group_id or '',
            due_date=form['due_date'],
            status='pending_deposit',
            deposit_amount=material.deposit_amount,
            deposit_status='draft',
            creater=form['login_name'],
        )

    def create(self, request, *args, **kwargs):
        """发起借用：支持单件 material_id / barcode，或购物车 material_ids 批量。"""
        from staff.apply_views import actor_staff
        openid = request.auth.openid
        form = self._parse_borrow_form(request)
        actor = actor_staff(request)
        staff_id = actor.id if actor else int(request.META.get('HTTP_OPERATOR') or 0)
        if not staff_id:
            raise APIException({'detail': '无法识别当前登录员工，请重新登录后再借用'})
        material_ids = request.data.get('material_ids') or []
        if isinstance(material_ids, str):
            material_ids = [x for x in material_ids.split(',') if x.strip()]
        material_ids = [int(x) for x in material_ids if str(x).strip().isdigit()]

        # material_ids：1 件当单件；2 件及以上走批量组
        if material_ids:
            id_set = list(dict.fromkeys(material_ids))
            materials_map = {
                m.id: m for m in MaterialModel.objects.filter(
                    openid=openid, id__in=id_set, is_delete=False
                )
            }
            if len(materials_map) != len(id_set):
                raise APIException({'detail': '部分物料不存在'})
            materials = [materials_map[i] for i in id_set]
            for m in materials:
                if m.status != 'in_stock':
                    raise APIException({'detail': f'物料不可借：{m.product_name}/{m.serial_no}'})
            if not form['equipment_demand']:
                names = []
                for m in materials:
                    if m.product_name not in names:
                        names.append(m.product_name)
                form['equipment_demand'] = '、'.join(names)

            if len(materials) == 1:
                with transaction.atomic():
                    order = self._create_one_borrow(openid, materials[0], form, staff_id)
                item = BorrowSerializer(order).data
                return Response({
                    'detail': '借用申请已创建',
                    'count': 1,
                    'apply_group_id': '',
                    'borrower_changed': form['borrower_changed'],
                    'results': [item],
                    **item,
                }, status=200)

            group_id = 'G' + datetime.now().strftime('%Y%m%d%H%M%S') + str(uuid.uuid4().hex[:6])
            created = []
            total_deposit = Decimal('0')
            with transaction.atomic():
                for m in materials:
                    order = self._create_one_borrow(openid, m, form, staff_id, group_id)
                    created.append(BorrowSerializer(order).data)
                    total_deposit += Decimal(str(m.deposit_amount or 0))
            return Response({
                'detail': '批量借用申请已创建',
                'apply_group_id': group_id,
                'count': len(created),
                'total_deposit': float(total_deposit),
                'borrower_changed': form['borrower_changed'],
                'results': created,
            }, status=200)

        # 单件（旧参数）
        material_id = request.data.get('material_id')
        barcode = str(request.data.get('barcode') or '').strip()
        if material_id:
            material = MaterialModel.objects.filter(openid=openid, id=material_id, is_delete=False).first()
        elif barcode:
            material = find_material_by_barcode(openid, barcode)
        else:
            raise APIException({'detail': '请指定物料或购物车清单'})
        if not material:
            raise APIException({'detail': '物料不存在'})
        if material.status != 'in_stock':
            raise APIException({'detail': '该物料当前不可借'})
        if not form['equipment_demand']:
            form['equipment_demand'] = material.product_name
        with transaction.atomic():
            order = self._create_one_borrow(openid, material, form, staff_id)
        item = BorrowSerializer(order).data
        return Response({
            'detail': '借用申请已创建',
            'count': 1,
            'apply_group_id': '',
            'borrower_changed': form['borrower_changed'],
            'results': [item],
            **item,
        }, status=200)

    @action(detail=True, methods=['post'], url_path='submit_deposit')
    def submit_deposit(self, request, pk=None):
        """上传押金信息并确认提交审批；同申请组批量单只需提交一次。"""
        order = self.get_object()
        if order.openid != request.auth.openid:
            raise APIException({'detail': '不能操作不属于你的数据'})
        if order.status not in ('pending_deposit', 'rejected'):
            raise APIException({'detail': '当前状态不可提交押金'})
        confirmed = request.data.get('deposit_confirmed')
        if confirmed is not True and str(confirmed).lower() not in ('1', 'true'):
            raise APIException({'detail': '请先确认押金信息无误'})
        payer = str(request.data.get('deposit_payer') or order.borrower_name)
        pay_time = str(request.data.get('deposit_pay_time') or '')
        pay_account = str(request.data.get('deposit_pay_account') or '')
        screenshot = str(request.data.get('deposit_screenshot') or order.deposit_screenshot or '')
        if not screenshot:
            raise APIException({'detail': '请上传押金付款截图'})

        targets = [order]
        if order.apply_group_id:
            siblings = list(BorrowModel.objects.filter(
                openid=order.openid,
                apply_group_id=order.apply_group_id,
                is_delete=False,
                status__in=('pending_deposit', 'rejected'),
            ).exclude(id=order.id))
            targets.extend(siblings)

        with transaction.atomic():
            for obj in targets:
                # 批量共用一张截图与付款信息；各单押金金额保留物料自身金额
                obj.deposit_payer = payer
                obj.deposit_pay_time = pay_time
                obj.deposit_pay_account = pay_account
                obj.deposit_screenshot = screenshot
                obj.deposit_confirmed = True
                obj.deposit_status = 'submitted'
                obj.status = 'pending_approve'
                obj.approve_remark = ''
                obj.save()

        return Response({
            'detail': '押金已提交' + (f'（同组 {len(targets)} 单）' if len(targets) > 1 else ''),
            'count': len(targets),
            'apply_group_id': order.apply_group_id or '',
            'results': [BorrowSerializer(o).data for o in targets],
        }, status=200)

    def _apply_approve(self, order, action_type, remark, approver):
        material = MaterialModel.objects.filter(id=order.material_id, openid=order.openid, is_delete=False).first()
        if action_type in ('pass', 'approve', '通过'):
            order.status = 'borrowed'
            order.deposit_status = 'approved'
            order.approve_by = approver
            order.approve_remark = remark or '审批通过'
            if material:
                material.status = 'borrowed'
                material.save(update_fields=['status', 'update_time'])
        else:
            order.status = 'rejected'
            order.deposit_status = 'rejected'
            order.approve_by = approver
            order.approve_remark = remark or '已驳回'
            order.deposit_confirmed = False
            if material:
                material.status = 'in_stock'
                material.save(update_fields=['status', 'update_time'])
        order.save()
        return order

    @action(detail=True, methods=['post'], url_path='approve')
    def approve(self, request, pk=None):
        if not request_is_manager(request):
            raise APIException({'detail': '仅总管/管理员可审批'})
        order = self.get_object()
        if order.openid != request.auth.openid:
            raise APIException({'detail': '不能操作不属于你的数据'})
        if order.status != 'pending_approve':
            raise APIException({'detail': '当前状态不可审批'})
        action_type = str(request.data.get('action') or 'pass')
        remark = str(request.data.get('approve_remark') or '')
        approver = operator_name(request)
        targets = [order]
        # 同申请组批量审批
        if order.apply_group_id:
            siblings = list(BorrowModel.objects.filter(
                openid=order.openid,
                apply_group_id=order.apply_group_id,
                is_delete=False,
                status='pending_approve',
            ).exclude(id=order.id))
            targets.extend(siblings)
        with transaction.atomic():
            for obj in targets:
                self._apply_approve(obj, action_type, remark, approver)
        return Response({
            'detail': '审批完成' + (f'（同组 {len(targets)} 单）' if len(targets) > 1 else ''),
            'count': len(targets),
            'apply_group_id': order.apply_group_id or '',
            'results': [BorrowSerializer(o).data for o in targets],
        }, status=200)

    @action(detail=True, methods=['post'], url_path='request_return')
    def request_return(self, request, pk=None):
        order = self.get_object()
        if order.openid != request.auth.openid:
            raise APIException({'detail': '不能操作不属于你的数据'})
        if order.status != 'borrowed':
            raise APIException({'detail': '仅借用中的单据可申请归还'})
        scan_code = str(request.data.get('barcode') or '').strip()
        serial_no = str(request.data.get('serial_no') or '').strip()
        if scan_code and scan_code != order.barcode:
            raise APIException({'detail': '扫码条码与借用物料不一致'})
        if serial_no and serial_no != order.serial_no:
            raise APIException({'detail': '序列号与借用物料不一致'})
        if not scan_code and not serial_no:
            raise APIException({'detail': '请确认序列号后提交归还'})
        order.status = 'pending_return'
        order.return_remark = str(request.data.get('return_remark') or '')
        order.save()
        data = BorrowSerializer(order).data
        if not request_is_manager(request):
            data = strip_barcode_fields(data)
        return Response(data, status=200)

    @action(detail=True, methods=['post'], url_path='confirm_return')
    def confirm_return(self, request, pk=None):
        if not request_is_manager(request):
            raise APIException({'detail': '仅总管/管理员可确认归还'})
        order = self.get_object()
        if order.openid != request.auth.openid:
            raise APIException({'detail': '不能操作不属于你的数据'})
        if order.status != 'pending_return':
            raise APIException({'detail': '当前状态不可验收归还'})
        material = MaterialModel.objects.filter(id=order.material_id, openid=order.openid, is_delete=False).first()
        refund = request.data.get('refund_amount')
        with transaction.atomic():
            order.status = 'returned'
            order.return_remark = str(request.data.get('return_remark') or order.return_remark)
            order.refund_amount = Decimal(str(refund if refund is not None else order.deposit_amount))
            order.deposit_status = 'refunded' if order.refund_amount >= order.deposit_amount else 'partial_refund'
            order.approve_by = order.approve_by or operator_name(request)
            order.save()
            if material:
                material.status = 'in_stock'
                material.save(update_fields=['status', 'update_time'])
        return Response(BorrowSerializer(order).data, status=200)

    @action(detail=True, methods=['post'], url_path='extend')
    def extend_due(self, request, pk=None):
        order = self.get_object()
        if order.openid != request.auth.openid:
            raise APIException({'detail': '不能操作不属于你的数据'})
        if order.status != 'borrowed':
            raise APIException({'detail': '仅借用中的单据可延期'})
        days = int(request.data.get('days') or 7)
        if days < 1 or days > 365:
            raise APIException({'detail': '延期天数不合法'})
        if order.extend_request_status == 'pending':
            raise APIException({'detail': '已有延期申请待管理员审批'})
        order.extend_requested_days = days
        order.extend_request_status = 'pending'
        order.extend_request_remark = str(request.data.get('remark') or '')
        order.save(update_fields=['extend_requested_days', 'extend_request_status', 'extend_request_remark', 'update_time'])
        return Response({'detail': '延期申请已提交，等待管理员审批', **BorrowSerializer(order).data}, status=200)

    @action(detail=True, methods=['post'], url_path='extend/action')
    def extend_action(self, request, pk=None):
        if not request_is_manager(request):
            raise APIException({'detail': '仅总管/管理员可审批延期'})
        order = self.get_object()
        if order.openid != request.auth.openid:
            raise APIException({'detail': '不能操作不属于你的数据'})
        if order.status != 'borrowed' or order.extend_request_status != 'pending':
            raise APIException({'detail': '当前没有待审批的延期申请'})
        action_type = str(request.data.get('action') or 'approve').lower()
        if action_type in ('approve', 'pass', '通过'):
            order.due_date = order.due_date + timedelta(days=order.extend_requested_days)
            order.extend_count += 1
            order.extend_request_status = 'approved'
            order.extend_request_remark = str(request.data.get('remark') or '审批通过')
        else:
            order.extend_request_status = 'rejected'
            order.extend_request_remark = str(request.data.get('remark') or '已驳回')
        order.save()
        return Response(BorrowSerializer(order).data, status=200)

    def _cancel_one(self, order):
        material = MaterialModel.objects.filter(id=order.material_id, openid=order.openid, is_delete=False).first()
        order.status = 'cancelled'
        order.save()
        if material and material.status == 'pending_borrow':
            # 若同物料还有其他有效借用单，则不回库
            still = BorrowModel.objects.filter(
                openid=order.openid,
                material_id=order.material_id,
                is_delete=False,
                status__in=('pending_deposit', 'pending_approve', 'borrowed', 'pending_return'),
            ).exclude(id=order.id).exists()
            if not still:
                material.status = 'in_stock'
                material.save(update_fields=['status', 'update_time'])
        return order

    @action(detail=True, methods=['post'], url_path='cancel')
    def cancel(self, request, pk=None):
        order = self.get_object()
        if order.openid != request.auth.openid:
            raise APIException({'detail': '不能操作不属于你的数据'})
        if order.status not in ('pending_deposit', 'pending_approve', 'rejected'):
            raise APIException({'detail': '当前状态不可取消'})
        targets = [order]
        if order.apply_group_id:
            siblings = list(BorrowModel.objects.filter(
                openid=order.openid,
                apply_group_id=order.apply_group_id,
                is_delete=False,
                status__in=('pending_deposit', 'pending_approve', 'rejected'),
            ).exclude(id=order.id))
            targets.extend(siblings)
        with transaction.atomic():
            for obj in targets:
                self._cancel_one(obj)
        return Response({
            'detail': '已取消' + (f'（同组 {len(targets)} 单）' if len(targets) > 1 else ''),
            'count': len(targets),
            'results': [BorrowSerializer(o).data for o in targets],
        }, status=200)


class ResaleView(APIView):
    """物料转销申请、管理员审批。"""
    def _row(self, obj):
        data = ResaleSerializer(obj).data
        data['attachments'] = [f'/media/{p}' for p in (obj.attachments or [])]
        data['attachment_names'] = [p.rsplit('/', 1)[-1] for p in (obj.attachments or [])]
        return data

    def get(self, request, *args, **kwargs):
        qs = ResaleModel.objects.filter(openid=request.auth.openid, is_delete=False)
        if request_is_manager(request):
            qs = qs.order_by('-id')
        else:
            qs = qs.filter(applicant_staff_id=int(request.META.get('HTTP_OPERATOR') or 0)).order_by('-id')
        return Response({'results': [self._row(o) for o in qs[:200]], 'count': qs.count()})

    def post(self, request, *args, **kwargs):
        from staff.apply_views import actor_staff
        actor = actor_staff(request)
        if not actor:
            raise APIException({'detail': '未找到当前操作人'})
        material_id = request.data.get('material_id')
        material = MaterialModel.objects.filter(id=material_id, openid=request.auth.openid, is_delete=False).first()
        borrow_id = int(request.data.get('borrow_id') or 0)
        borrow = BorrowModel.objects.filter(id=borrow_id, openid=request.auth.openid, is_delete=False).first() if borrow_id else None
        if not material and borrow:
            material = MaterialModel.objects.filter(id=borrow.material_id, openid=request.auth.openid, is_delete=False).first()
        if not material:
            raise APIException({'detail': '当前物料不可申请转销'})
        if borrow:
            if material.id != borrow.material_id or material.status != 'borrowed' or borrow.status != 'borrowed':
                raise APIException({'detail': '当前借用单不可申请转销'})
            if not request_is_manager(request) and borrow.borrower_staff_id != actor.id:
                raise APIException({'detail': '不能为其他员工的借用单申请转销'})
        elif material.status != 'in_stock':
            raise APIException({'detail': '只有在库物料可以直接申请转销'})
        files = request.FILES.getlist('attachments') or request.FILES.getlist('attachment')
        if not files:
            raise APIException({'detail': '请上传至少一个转销附件'})
        if sum(f.size for f in files) > 30 * 1024 * 1024:
            raise APIException({'detail': '转销附件总大小不能超过30MB'})
        folder = os.path.join(settings.MEDIA_ROOT, request.auth.openid, 'resale')
        os.makedirs(folder, exist_ok=True)
        paths = []
        for f in files:
            ext = os.path.splitext(f.name)[1].lower()
            if ext not in ('.pdf', '.png', '.jpg', '.jpeg', '.webp', '.xls', '.xlsx', '.txt', '.doc', '.docx'):
                raise APIException({'detail': f'不支持附件类型：{ext}'})
            name = f'{datetime.now().strftime("%Y%m%d%H%M%S")}_{uuid.uuid4().hex[:8]}{ext}'
            path = os.path.join(folder, name)
            with open(path, 'wb+') as dest:
                for chunk in f.chunks():
                    dest.write(chunk)
            paths.append(f'{request.auth.openid}/resale/{name}')
        obj = ResaleModel.objects.create(material_id=material.id, borrow_id=borrow.id if borrow else 0,
            applicant_staff_id=actor.id, applicant_name=actor.real_name or actor.staff_name,
            reason=str(request.data.get('reason') or ''), attachments=paths, openid=request.auth.openid)
        material.status = 'pending_resale'
        material.save(update_fields=['status', 'update_time'])
        return Response({'detail': '转销申请已提交', **self._row(obj)}, status=200)


class ResaleActionView(APIView):
    def post(self, request, pk, *args, **kwargs):
        if not request_is_manager(request):
            raise APIException({'detail': '仅总管/管理员可审批转销'})
        obj = ResaleModel.objects.filter(id=pk, openid=request.auth.openid, is_delete=False).first()
        if not obj or obj.status != 'pending':
            raise APIException({'detail': '转销申请不存在或已处理'})
        material = MaterialModel.objects.filter(id=obj.material_id, openid=obj.openid, is_delete=False).first()
        action = str(request.data.get('action') or 'approve').lower()
        obj.status = 'approved' if action in ('approve', 'pass', '通过') else 'rejected'
        obj.review_remark = str(request.data.get('remark') or '')
        obj.save()
        if material:
            material.status = 'resold' if obj.status == 'approved' else ('borrowed' if obj.borrow_id else 'in_stock')
            material.save(update_fields=['status', 'update_time'])
        if obj.status == 'approved' and obj.borrow_id:
            BorrowModel.objects.filter(id=obj.borrow_id).update(status='converted_to_resale')
        return Response({'detail': '转销审批已处理', 'result': ResaleSerializer(obj).data})


class PaymentCodeView(APIView):
    """返回实验室收款码，供提交押金时展示。"""
    authentication_classes = []
    permission_classes = []

    def get(self, request, *args, **kwargs):
        path = os.path.join(settings.BASE_DIR, 'img', '支付宝收款码.jpg')
        if not os.path.exists(path):
            raise APIException({'detail': '收款码文件不存在'})
        return FileResponse(open(path, 'rb'), content_type='image/jpeg')


class DepositUploadView(APIView):
    def post(self, request, *args, **kwargs):
        f = request.FILES.get('file')
        if not f:
            raise APIException({'detail': '请选择一个文件'})
        ext = os.path.splitext(f.name)[1].lower()
        if ext not in ('.jpg', '.jpeg', '.png', '.webp', '.bmp', '.gif'):
            raise APIException({'detail': '不支持该文件类型'})
        openid = request.auth.openid
        folder = os.path.join(settings.MEDIA_ROOT, openid, 'lab_deposit')
        os.makedirs(folder, exist_ok=True)
        filename = f'{datetime.now().strftime("%Y%m%d%H%M%S")}_{uuid.uuid4().hex[:8]}{ext}'
        path = os.path.join(folder, filename)
        with open(path, 'wb+') as dest:
            for chunk in f.chunks():
                dest.write(chunk)
        rel = f'{openid}/lab_deposit/{filename}'.replace('\\', '/')
        # 简易 OCR 预填：尝试从文件名/后续手填；这里给出可编辑默认值
        ocr = {
            'deposit_payer': '',
            'deposit_pay_time': timezone.now().strftime('%Y-%m-%d %H:%M:%S'),
            'deposit_pay_account': '',
            'deposit_amount': None,
            'hint': '已上传截图，请核对并补全付款信息后确认提交'
        }
        return Response({
            'path': rel,
            'url': f'/media/{rel}',
            'ocr': ocr,
        }, status=200)


class ProfileView(APIView):
    def get(self, request, *args, **kwargs):
        from staff.apply_views import actor_staff
        openid = request.auth.openid
        actor = actor_staff(request)
        staff_id = actor.id if actor else int(request.META.get('HTTP_OPERATOR') or 0)
        name = (actor.real_name or actor.staff_name) if actor else (getattr(request.auth, 'name', '') or '')
        materials = MaterialModel.objects.filter(openid=openid, is_delete=False)
        material_total = materials.count()
        in_stock = materials.filter(status='in_stock').count()
        borrowed = materials.filter(status='borrowed').count()
        my_borrowed = BorrowModel.objects.filter(
            openid=openid, is_delete=False, borrower_staff_id=staff_id, status='borrowed'
        ).count()
        pending_approve = BorrowModel.objects.filter(openid=openid, is_delete=False, status='pending_approve').count()
        overdue = BorrowModel.objects.filter(
            openid=openid, is_delete=False, status='borrowed', due_date__lt=timezone.now().date()
        ).count()
        return Response({
            'name': name,
            'openid': openid,
            'staff_id': staff_id,
            'email': actor.email if actor else '',
            'materials': [{
                'id': item.id,
                'product_type': item.product_type,
                'product_name': item.product_name,
                'serial_no': item.serial_no,
                'barcode': item.barcode,
                'status': item.status,
                'location': item.location,
            } for item in materials.order_by('-id')[:100]],
            'my_borrows': [{
                'id': borrow.id,
                'product_name': borrow.product_name,
                'serial_no': borrow.serial_no,
                'status': borrow.status,
                'due_date': borrow.due_date.strftime('%Y-%m-%d') if borrow.due_date else '',
            } for borrow in BorrowModel.objects.filter(
                openid=openid, is_delete=False, borrower_staff_id=staff_id
            ).order_by('-id')[:100]],
            'stats': {
                'material_total': material_total,
                'in_stock': in_stock,
                'borrowed': borrowed,
                'my_borrowed': my_borrowed,
                'pending_approve': pending_approve,
                'overdue': overdue,
            }
        }, status=200)


class LabSettingsView(APIView):
    def get(self, request, *args, **kwargs):
        from .models import LabSettingsModel
        openid = request.auth.openid
        ratio = get_deposit_ratio(openid)
        obj = LabSettingsModel.objects.filter(openid=openid).first()
        return Response({
            'deposit_ratio': ratio,
            'deposit_ratio_percent': round(ratio * 100, 2),
            'locations': list(LOCATION_OPTIONS),
            'cloud_log_interval_minutes': int(getattr(obj, 'cloud_log_interval_minutes', 60) or 60),
            'cloud_log_enabled': bool(getattr(obj, 'cloud_log_enabled', True)),
            'cloud_log_last_upload': obj.cloud_log_last_upload.strftime('%Y-%m-%d %H:%M:%S') if obj and obj.cloud_log_last_upload else '',
        }, status=200)

    def post(self, request, *args, **kwargs):
        return self._save(request)

    def put(self, request, *args, **kwargs):
        return self._save(request)

    def _save(self, request):
        from staff.apply_views import actor_staff
        from staff.roles import is_manager_role, normalize_role, MASTER
        from .models import LabSettingsModel
        actor = actor_staff(request)
        if not actor or not is_manager_role(actor.staff_type):
            raise APIException({'detail': '仅总管/管理员可修改设置'})
        openid = request.auth.openid
        obj, _ = LabSettingsModel.objects.get_or_create(openid=openid)

        # 押金比例：管理员/总管可改
        ratio = request.data.get('deposit_ratio')
        percent = request.data.get('deposit_ratio_percent')
        updated_materials = 0
        if percent is not None or ratio is not None:
            if percent is not None and ratio is None:
                ratio = float(percent) / 100.0
            try:
                ratio = float(ratio)
            except Exception:
                raise APIException({'detail': '押金比例无效'})
            if ratio <= 0 or ratio > 1:
                raise APIException({'detail': '押金比例需在 0~100% 之间'})
            obj.deposit_ratio = ratio
            apply_all = str(request.data.get('apply_all') or '').lower() in ('1', 'true', 'yes')
            if apply_all:
                for m in MaterialModel.objects.filter(openid=openid, is_delete=False):
                    m.deposit_amount = calc_deposit(m.valuation, ratio)
                    m.save(update_fields=['deposit_amount', 'update_time'])
                    updated_materials += 1

        # 云日志间隔：仅总管
        if 'cloud_log_interval_minutes' in request.data or 'cloud_log_enabled' in request.data:
            if normalize_role(actor.staff_type) != MASTER:
                raise APIException({'detail': '仅总管可修改云日志上传设置'})
            if 'cloud_log_interval_minutes' in request.data:
                try:
                    minutes = int(request.data.get('cloud_log_interval_minutes'))
                except Exception:
                    raise APIException({'detail': '云日志上传间隔无效'})
                if minutes < 5 or minutes > 24 * 60:
                    raise APIException({'detail': '云日志上传间隔需在 5~1440 分钟'})
                obj.cloud_log_interval_minutes = minutes
            if 'cloud_log_enabled' in request.data:
                obj.cloud_log_enabled = str(request.data.get('cloud_log_enabled')).lower() in ('1', 'true', 'yes')

        obj.save()
        return Response({
            'detail': 'success',
            'deposit_ratio': float(obj.deposit_ratio),
            'deposit_ratio_percent': round(float(obj.deposit_ratio) * 100, 2),
            'updated_materials': updated_materials,
            'cloud_log_interval_minutes': obj.cloud_log_interval_minutes,
            'cloud_log_enabled': obj.cloud_log_enabled,
            'cloud_log_last_upload': obj.cloud_log_last_upload.strftime('%Y-%m-%d %H:%M:%S') if obj.cloud_log_last_upload else '',
        }, status=200)


class OperationLogView(APIView):
    def get(self, request, *args, **kwargs):
        from staff.apply_views import actor_staff
        from staff.roles import is_manager_role
        from .models import OperationLogModel
        from .oplog import filter_logs_for_actor
        actor = actor_staff(request)
        if not actor or not is_manager_role(actor.staff_type):
            raise APIException({'detail': '无权查看操作日志'})
        qs = OperationLogModel.objects.filter(openid=request.auth.openid)
        qs = filter_logs_for_actor(qs, actor)
        keyword = str(request.GET.get('search') or '').strip()
        if keyword:
            qs = qs.filter(
                Q(actor_name__icontains=keyword) |
                Q(action__icontains=keyword) |
                Q(path__icontains=keyword) |
                Q(detail__icontains=keyword)
            )
        rows = []
        for o in qs[:300]:
            action = o.action
            if action == f'{o.method} {o.path}':
                from .action_desc import describe_operation
                action, fallback_detail = describe_operation(
                    type('Request', (), {'method': o.method, 'path': o.path, 'data': {}, 'body': b'', 'FILES': {}})(),
                    o.status_code,
                )
                detail = o.detail or fallback_detail
            else:
                detail = o.detail
            rows.append({
                'id': o.id,
                'actor_name': o.actor_name,
                'actor_role': o.actor_role,
                'module': o.module,
                'action': action,
                'method': o.method,
                'path': o.path,
                'detail': detail,
                'ip': o.ip,
                'status_code': o.status_code,
                'synced': o.synced,
                'create_time': o.create_time.strftime('%Y-%m-%d %H:%M:%S') if o.create_time else '',
            })
        return Response({'results': rows, 'count': len(rows)}, status=200)


class CloudLogUploadView(APIView):
    def post(self, request, *args, **kwargs):
        from staff.apply_views import actor_staff
        from staff.roles import normalize_role, MASTER
        from .cloud_logs import upload_pending_logs
        actor = actor_staff(request)
        if not actor or normalize_role(actor.staff_type) != MASTER:
            raise APIException({'detail': '仅总管可手动上传云日志'})
        result = upload_pending_logs()
        if not result.get('ok'):
            raise APIException({'detail': result.get('detail') or '上传失败'})
        return Response(result, status=200)


class DepositApplyView(APIView):
    def get(self, request, *args, **kwargs):
        from .models import DepositApplyModel
        from staff.apply_views import actor_staff
        from staff.roles import is_manager_role
        openid = request.auth.openid
        actor = actor_staff(request)
        qs = DepositApplyModel.objects.filter(openid=openid, is_delete=False)
        status = request.GET.get('status') or 'pending'
        if status != 'all':
            qs = qs.filter(status=status)
        if actor and not is_manager_role(actor.staff_type):
            qs = qs.filter(applicant=actor.staff_name)
        rows = []
        for o in qs[:200]:
            rows.append({
                'id': o.id,
                'material_id': o.material_id,
                'barcode': o.barcode,
                'old_deposit': float(o.old_deposit),
                'new_deposit': float(o.new_deposit),
                'reason': o.reason,
                'status': o.status,
                'applicant': o.applicant,
                'approve_by': o.approve_by,
                'remark': o.remark,
                'create_time': o.create_time.strftime('%Y-%m-%d %H:%M:%S') if o.create_time else '',
            })
        return Response({'results': rows, 'count': len(rows), 'next': None, 'previous': None}, status=200)

    def post(self, request, *args, **kwargs):
        from .models import DepositApplyModel
        from staff.apply_views import actor_staff
        from staff.roles import is_manager_role
        actor = actor_staff(request)
        if not actor:
            raise APIException({'detail': '未找到当前员工'})
        openid = request.auth.openid
        material_id = request.data.get('material_id')
        new_deposit = request.data.get('new_deposit')
        ratio_percent = request.data.get('ratio_percent')
        reason = str(request.data.get('reason') or '').strip()
        m = MaterialModel.objects.filter(id=material_id, openid=openid, is_delete=False).first()
        if not m:
            raise APIException({'detail': '物料不存在'})
        # 支持按比例改押金
        if ratio_percent is not None and (new_deposit is None or new_deposit == ''):
            try:
                rp = float(ratio_percent)
            except Exception:
                raise APIException({'detail': '押金比例无效'})
            if rp <= 0 or rp > 100:
                raise APIException({'detail': '押金比例需在 0~100 之间'})
            new_deposit = calc_deposit(m.valuation, rp / 100.0)
        try:
            new_deposit = Decimal(str(new_deposit))
        except Exception:
            raise APIException({'detail': '新押金金额无效'})
        if is_manager_role(actor.staff_type):
            m.deposit_amount = new_deposit
            m.save(update_fields=['deposit_amount', 'update_time'])
            return Response({'detail': '已直接修改押金', 'deposit_amount': float(m.deposit_amount)}, status=200)
        obj = DepositApplyModel.objects.create(
            material_id=m.id,
            barcode=m.barcode,
            old_deposit=m.deposit_amount,
            new_deposit=new_deposit,
            reason=reason,
            applicant=actor.staff_name,
            openid=openid,
        )
        return Response({'detail': '已提交押金修改申请，等待审批', 'id': obj.id}, status=200)


class DepositApplyActionView(APIView):
    def post(self, request, pk, *args, **kwargs):
        from .models import DepositApplyModel
        from staff.apply_views import actor_staff
        from staff.roles import is_manager_role
        actor = actor_staff(request)
        if not actor or not is_manager_role(actor.staff_type):
            raise APIException({'detail': '仅总管/管理员可审批押金申请'})
        obj = DepositApplyModel.objects.filter(id=pk, openid=request.auth.openid, is_delete=False).first()
        if not obj:
            raise APIException({'detail': '申请不存在'})
        if obj.status != DepositApplyModel.STATUS_PENDING:
            raise APIException({'detail': '该申请已处理'})
        action = str(request.data.get('action') or 'approve')
        remark = str(request.data.get('remark') or '')
        if action in ('reject', '驳回'):
            obj.status = DepositApplyModel.STATUS_REJECTED
            obj.remark = remark or '已驳回'
            obj.approve_by = actor.staff_name
            obj.save()
            return Response({'detail': '已驳回'}, status=200)
        m = MaterialModel.objects.filter(id=obj.material_id, openid=obj.openid, is_delete=False).first()
        if not m:
            raise APIException({'detail': '物料不存在，无法通过'})
        m.deposit_amount = obj.new_deposit
        m.save(update_fields=['deposit_amount', 'update_time'])
        obj.status = DepositApplyModel.STATUS_APPROVED
        obj.remark = remark or '已通过'
        obj.approve_by = actor.staff_name
        obj.save()
        return Response({'detail': '已通过并更新押金'}, status=200)


class SuggestionView(APIView):
    """用户提交建议；列表仅返回本人提交记录。"""

    def get(self, request, *args, **kwargs):
        from staff.apply_views import actor_staff
        actor = actor_staff(request)
        if not actor:
            raise APIException({'detail': '未找到当前操作人'})
        qs = SuggestionTodoModel.objects.filter(
            openid=request.auth.openid,
            is_delete=False,
            submitter_staff_id=actor.id,
        ).order_by('-id')[:100]
        rows = [{
            'id': o.id,
            'content': o.content,
            'attachment': o.attachment.url if o.attachment else '',
            'attachment_name': o.attachment.name.rsplit('/', 1)[-1] if o.attachment else '',
            'status': o.status,
            'status_label': '已办理' if o.status == SuggestionTodoModel.STATUS_DONE else '待办',
            'handled_by': o.handled_by,
            'handled_time': o.handled_time.strftime('%Y-%m-%d %H:%M:%S') if o.handled_time else '',
            'handle_remark': o.handle_remark,
            'create_time': o.create_time.strftime('%Y-%m-%d %H:%M:%S') if o.create_time else '',
        } for o in qs]
        return Response({'results': rows, 'count': len(rows)}, status=200)

    def post(self, request, *args, **kwargs):
        from staff.apply_views import actor_staff
        actor = actor_staff(request)
        if not actor:
            raise APIException({'detail': '未找到当前操作人'})
        content = str(request.data.get('content') or '').strip()
        if not content:
            raise APIException({'detail': '请填写建议内容'})
        attachment = request.data.get('attachment')
        if attachment and attachment.size > 10 * 1024 * 1024:
            raise APIException({'detail': '附件不能超过10MB'})
        obj = SuggestionTodoModel.objects.create(
            openid=request.auth.openid,
            content=content,
            submitter_name=actor.real_name or actor.staff_name,
            submitter_staff_id=actor.id,
            attachment=attachment,
        )
        return Response({'detail': '建议已提交', 'id': obj.id, 'attachment': obj.attachment.url if obj.attachment else ''}, status=200)


class TodoView(APIView):
    """管理员/总管共享代办；办理后双方同步为已办理。"""

    def get(self, request, *args, **kwargs):
        from staff.apply_views import actor_staff
        from staff.roles import is_manager_role
        actor = actor_staff(request)
        if not actor or not is_manager_role(actor.staff_type):
            raise APIException({'detail': '仅总管/管理员可查看代办'})
        status = str(request.GET.get('status') or SuggestionTodoModel.STATUS_PENDING).strip()
        qs = SuggestionTodoModel.objects.filter(openid=request.auth.openid, is_delete=False)
        if status in (SuggestionTodoModel.STATUS_PENDING, SuggestionTodoModel.STATUS_DONE):
            qs = qs.filter(status=status)
        qs = qs.order_by('-id')[:200]
        rows = [{
            'id': o.id,
            'content': o.content,
            'attachment': o.attachment.url if o.attachment else '',
            'attachment_name': o.attachment.name.rsplit('/', 1)[-1] if o.attachment else '',
            'submitter_name': o.submitter_name,
            'status': o.status,
            'status_label': '已办理' if o.status == SuggestionTodoModel.STATUS_DONE else '待办',
            'handled_by': o.handled_by,
            'handled_time': o.handled_time.strftime('%Y-%m-%d %H:%M:%S') if o.handled_time else '',
            'handle_remark': o.handle_remark,
            'create_time': o.create_time.strftime('%Y-%m-%d %H:%M:%S') if o.create_time else '',
        } for o in qs]
        return Response({'results': rows, 'count': len(rows)}, status=200)


class TodoCompleteView(APIView):
    def post(self, request, pk, *args, **kwargs):
        from staff.apply_views import actor_staff
        from staff.roles import is_manager_role
        actor = actor_staff(request)
        if not actor or not is_manager_role(actor.staff_type):
            raise APIException({'detail': '仅总管/管理员可办理代办'})
        todos = SuggestionTodoModel.objects.filter(
            id=pk, openid=request.auth.openid, is_delete=False
        )
        obj = todos.first()
        if not obj:
            raise APIException({'detail': '代办不存在'})
        if obj.status == SuggestionTodoModel.STATUS_DONE:
            return Response({'detail': '该代办已办理完毕', 'id': obj.id}, status=200)
        handled_time = timezone.now()
        updated = todos.filter(status=SuggestionTodoModel.STATUS_PENDING).update(
            status=SuggestionTodoModel.STATUS_DONE,
            handled_by=actor.real_name or actor.staff_name,
            handled_time=handled_time,
            handle_remark=str(request.data.get('remark') or '').strip(),
            update_time=handled_time,
        )
        if not updated:
            return Response({'detail': '该代办已办理完毕', 'id': obj.id}, status=200)
        return Response({'detail': '已办理完毕', 'id': obj.id}, status=200)
