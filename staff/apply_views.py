from django.contrib.auth.models import User
from django.db import transaction
from django.utils import timezone
from rest_framework.exceptions import APIException
from rest_framework.response import Response
from rest_framework.views import APIView

from userprofile.models import Users
from utils.md5 import Md5
from .apply_models import RegisterApplyModel, RenameApplyModel
from .models import ListModel
from .roles import (
    ADMIN, MASTER, SALES, TECHNICAL, USER_ROLES,
    can_approve_admin_apply, can_approve_user_apply, can_manage_staff,
    normalize_role, role_label
)


def get_master_openid():
    staff = ListModel.objects.filter(staff_type=MASTER, is_delete=False).order_by('id').first()
    if staff:
        return staff.openid
    user = Users.objects.filter(developer=True, is_delete=False).order_by('id').first()
    return user.openid if user else ''


def actor_staff(request):
    openid = getattr(request.auth, 'openid', None)
    # 会话已绑定 Users.name：同一 openid 多账号时必须以登录名为准，避免 Operator 串权
    name = getattr(request.auth, 'name', '') or ''
    if name:
        by_name = ListModel.objects.filter(openid=openid, staff_name=name, is_delete=False).first()
        if by_name:
            return by_name
    operator = request.META.get('HTTP_OPERATOR') or 0
    try:
        operator = int(operator)
    except Exception:
        operator = 0
    if operator:
        return ListModel.objects.filter(id=operator, openid=openid, is_delete=False).first()
    return None


class TenantPublicView(APIView):
    """单租户：返回总管 openid，供用户登录自动填充（无需鉴权）"""
    authentication_classes = []
    permission_classes = []
    throttle_classes = []

    def get(self, request, *args, **kwargs):
        openid = get_master_openid()
        if not openid:
            raise APIException({'detail': '系统尚未初始化总管账号'})
        # The tenant identifier is also used by legacy clients as an API token.
        # Report availability without disclosing the credential.
        return Response({'available': True}, status=200)


class RegisterApplyView(APIView):
    """公开：提交注册申请（管理员 / 用户）"""
    authentication_classes = []
    permission_classes = []
    throttle_classes = []

    def post(self, request, *args, **kwargs):
        data = request.data
        apply_type = str(data.get('apply_type') or '').strip()
        hiklink = str(data.get('name') or data.get('hiklink') or '').strip()
        real_name = str(data.get('real_name') or '').strip()
        email = str(data.get('email') or '').strip()
        password1 = str(data.get('password1') or '')
        password2 = str(data.get('password2') or '')
        staff_type = normalize_role(data.get('staff_type') or '')

        if apply_type not in (RegisterApplyModel.APPLY_ADMIN, RegisterApplyModel.APPLY_USER):
            raise APIException({'detail': '申请类型不正确'})
        if not hiklink:
            raise APIException({'detail': '请输入 HikLink 账号'})
        if not real_name:
            raise APIException({'detail': '请输入姓名'})
        if not email:
            raise APIException({'detail': '请输入邮箱（请填写HikLink外部邮箱）'})
        from django.core.validators import validate_email
        try:
            validate_email(email)
        except Exception:
            raise APIException({'detail': '请输入有效邮箱（请填写HikLink外部邮箱）'})
        if not password1:
            raise APIException({'detail': '密码不能为空'})
        if password1 != password2:
            raise APIException({'detail': '两次密码不一致'})

        if apply_type == RegisterApplyModel.APPLY_ADMIN:
            staff_type = ADMIN
        else:
            if staff_type not in USER_ROLES:
                raise APIException({'detail': '用户职位仅可选：销售、技术'})

        openid = get_master_openid()
        if not openid:
            raise APIException({'detail': '系统尚未初始化总管账号'})

        if User.objects.filter(username=hiklink).exists():
            raise APIException({'detail': '该 HikLink 账号已存在'})
        if ListModel.objects.filter(openid=openid, staff_name=hiklink, is_delete=False).exists():
            raise APIException({'detail': '该 HikLink 账号已存在'})
        if RegisterApplyModel.objects.filter(
            openid=openid, hiklink=hiklink, status=RegisterApplyModel.STATUS_PENDING, is_delete=False
        ).exists():
            raise APIException({'detail': '该账号已有待审批申请，请勿重复提交'})

        from django.contrib.auth.hashers import make_password
        obj = RegisterApplyModel.objects.create(
            apply_type=apply_type,
            staff_type=staff_type,
            hiklink=hiklink,
            real_name=real_name,
            email=email,
            password=make_password(password1),
            openid=openid,
            status=RegisterApplyModel.STATUS_PENDING,
        )
        tip = '已提交管理员注册申请，请等待总管审批' if apply_type == RegisterApplyModel.APPLY_ADMIN else \
            '已提交用户注册申请，请等待管理员审批'
        return Response({
            'code': '200',
            'msg': tip,
            'data': {
                'id': obj.id,
                'apply_type': obj.apply_type,
                'staff_type': obj.staff_type,
                'staff_type_label': role_label(obj.staff_type),
                'hiklink': obj.hiklink,
                'real_name': obj.real_name,
                'email': obj.email,
                'status': obj.status,
            }
        }, status=200)


class RegisterApplyListView(APIView):
    """登录后：查看待审批/历史申请"""

    def get(self, request, *args, **kwargs):
        actor = actor_staff(request)
        if not actor:
            raise APIException({'detail': '未找到当前员工信息'})
        role = normalize_role(actor.staff_type)
        qs = RegisterApplyModel.objects.filter(openid=request.auth.openid, is_delete=False)
        status = request.GET.get('status') or RegisterApplyModel.STATUS_PENDING
        if status != 'all':
            qs = qs.filter(status=status)

        if role == MASTER:
            # 总管看全部
            pass
        elif role == ADMIN:
            # 管理员只能看用户申请，不能看管理员申请
            qs = qs.filter(apply_type=RegisterApplyModel.APPLY_USER)
        else:
            raise APIException({'detail': '无权查看注册申请'})

        rows = []
        for o in qs[:200]:
            rows.append({
                'id': o.id,
                'apply_type': o.apply_type,
                'apply_type_label': '管理员' if o.apply_type == RegisterApplyModel.APPLY_ADMIN else '用户',
                'staff_type': o.staff_type,
                'staff_type_label': role_label(o.staff_type),
                'hiklink': o.hiklink,
                'real_name': o.real_name,
                'status': o.status,
                'remark': o.remark,
                'approve_by': o.approve_by,
                'create_time': o.create_time.strftime('%Y-%m-%d %H:%M:%S') if o.create_time else '',
            })
        return Response({'results': rows, 'count': len(rows), 'next': None, 'previous': None}, status=200)


class RegisterApplyActionView(APIView):
    """审批通过/驳回"""

    def post(self, request, pk, *args, **kwargs):
        actor = actor_staff(request)
        if not actor:
            raise APIException({'detail': '未找到当前员工信息'})
        role = normalize_role(actor.staff_type)
        action = str(request.data.get('action') or 'approve').strip()
        remark = str(request.data.get('remark') or '').strip()

        obj = RegisterApplyModel.objects.filter(
            id=pk, openid=request.auth.openid, is_delete=False
        ).first()
        if not obj:
            raise APIException({'detail': '申请不存在'})
        if obj.status != RegisterApplyModel.STATUS_PENDING:
            raise APIException({'detail': '该申请已处理'})

        if obj.apply_type == RegisterApplyModel.APPLY_ADMIN:
            if not can_approve_admin_apply(role):
                raise APIException({'detail': '仅总管可审批管理员注册申请'})
        else:
            if not can_approve_user_apply(role):
                raise APIException({'detail': '仅总管或管理员可审批用户注册申请'})

        if action in ('reject', '驳回'):
            obj.status = RegisterApplyModel.STATUS_REJECTED
            obj.remark = remark or '已驳回'
            obj.approve_by = actor.staff_name
            obj.password = ''
            obj.save()
            return Response({'detail': '已驳回', 'id': obj.id}, status=200)

        # approve
        with transaction.atomic():
            if User.objects.filter(username=obj.hiklink).exists() or ListModel.objects.filter(
                openid=obj.openid, staff_name=obj.hiklink, is_delete=False
            ).exists():
                raise APIException({'detail': '该 HikLink 账号已存在，无法通过'})

            staff = ListModel.objects.create(
                openid=obj.openid,
                staff_name=obj.hiklink,
                real_name=obj.real_name,
                email=obj.email,
                staff_type=obj.staff_type,
            )

            # 管理员/销售/技术：一律用注册密码开通登录账号
            from .account_sync import ensure_login_user
            ensure_login_user(
                obj.hiklink, obj.password, obj.openid,
                developer=False, password_is_hashed=True,
            )

            obj.status = RegisterApplyModel.STATUS_APPROVED
            obj.remark = remark or '已通过'
            obj.approve_by = actor.staff_name
            obj.password = ''
            obj.save()

        result = {
            'detail': '审批通过，请使用注册时的 HikLink 与密码登录',
            'id': obj.id,
            'hiklink': obj.hiklink,
            'real_name': obj.real_name,
            'email': obj.email,
            'staff_type': obj.staff_type,
            'staff_type_label': role_label(obj.staff_type),
            'staff_id': staff.id,
        }
        return Response(result, status=200)


class MyRoleView(APIView):
    def get(self, request, *args, **kwargs):
        actor = actor_staff(request)
        if not actor:
            # 兼容：管理员登录后 login_id 可能是 staff id
            return Response({
                'staff_type': '',
                'staff_type_label': '',
                'can_approve_admin': False,
                'can_approve_user': False,
                'can_create': [],
            }, status=200)
        role = normalize_role(actor.staff_type)
        from .roles import MASTER_CAN_CREATE, ADMIN_CAN_CREATE
        can_create = []
        if role == MASTER:
            can_create = list(MASTER_CAN_CREATE)
        elif role == ADMIN:
            can_create = list(ADMIN_CAN_CREATE)
        return Response({
            'id': actor.id,
            'staff_name': actor.staff_name,
            'real_name': actor.real_name,
            'email': actor.email,
            'staff_type': role,
            'staff_type_label': role_label(role),
            'can_approve_admin': can_approve_admin_apply(role),
            'can_approve_user': can_approve_user_apply(role),
            'can_create': [{'value': c, 'label': role_label(c)} for c in can_create],
        }, status=200)


class ProfileUpdateView(APIView):
    def post(self, request, *args, **kwargs):
        actor = actor_staff(request)
        if not actor:
            raise APIException({'detail': '未找到当前员工信息'})
        if request.data.get('staff_name') or request.data.get('new_name') or request.data.get('username'):
            raise APIException({'detail': '不支持修改登录账号'})
        email = str(request.data.get('email') or '').strip()
        password = str(request.data.get('password') or '')
        password2 = str(request.data.get('password2') or '')
        if email:
            from django.core.validators import validate_email
            try:
                validate_email(email)
            except Exception:
                raise APIException({'detail': '请输入有效邮箱'})
            actor.email = email
        if password:
            if password != password2:
                raise APIException({'detail': '两次密码不一致'})
            if len(password) < 6:
                raise APIException({'detail': '密码至少6位'})
            from .account_sync import ensure_login_user
            ensure_login_user(actor.staff_name, password, actor.openid, developer=False)
        actor.save(update_fields=['email', 'update_time'])
        return Response({'detail': '个人资料已更新', 'email': actor.email, 'ok': True}, status=200)


class RenameApplyView(APIView):
    """用户提交更改用户名申请。"""
    def post(self, request, *args, **kwargs):
        actor = actor_staff(request)
        if not actor:
            raise APIException({'detail': '未找到当前员工信息'})
        new_name = str(request.data.get('new_name') or request.data.get('staff_name') or '').strip()
        if not new_name:
            raise APIException({'detail': '请填写新用户名'})
        if new_name == actor.staff_name:
            raise APIException({'detail': '新用户名与当前相同'})
        if ListModel.objects.filter(openid=actor.openid, staff_name=new_name, is_delete=False).exists():
            raise APIException({'detail': '该用户名已被占用'})
        if User.objects.filter(username=new_name).exists():
            raise APIException({'detail': '该用户名已被占用'})
        if RenameApplyModel.objects.filter(
            openid=actor.openid, staff_id=actor.id, status=RenameApplyModel.STATUS_PENDING, is_delete=False
        ).exists():
            raise APIException({'detail': '已有待审批的改名申请'})
        obj = RenameApplyModel.objects.create(
            staff_id=actor.id,
            old_name=actor.staff_name,
            new_name=new_name,
            applicant_name=actor.real_name or actor.staff_name,
            openid=actor.openid,
        )
        return Response({'detail': '改名申请已提交，等待上级审批', 'id': obj.id, 'ok': True}, status=200)

    def get(self, request, *args, **kwargs):
        actor = actor_staff(request)
        if not actor:
            raise APIException({'detail': '未找到当前员工信息'})
        role = normalize_role(actor.staff_type)
        qs = RenameApplyModel.objects.filter(openid=actor.openid, is_delete=False)
        status = request.GET.get('status') or 'pending'
        if status != 'all':
            qs = qs.filter(status=status)
        # 非管理员只能看自己的；管理员看可管理的下级申请
        if role not in (MASTER, ADMIN):
            qs = qs.filter(staff_id=actor.id)
        rows = []
        for o in qs.order_by('-id')[:200]:
            target = ListModel.objects.filter(id=o.staff_id, is_delete=False).first()
            if role in (MASTER, ADMIN) and target and not can_manage_staff(role, target.staff_type):
                if o.staff_id != actor.id:
                    continue
            rows.append({
                'id': o.id,
                'staff_id': o.staff_id,
                'old_name': o.old_name,
                'new_name': o.new_name,
                'applicant_name': o.applicant_name,
                'status': o.status,
                'remark': o.remark,
                'approve_by': o.approve_by,
                'create_time': o.create_time.strftime('%Y-%m-%d %H:%M:%S') if o.create_time else '',
            })
        return Response({'results': rows, 'count': len(rows)}, status=200)


class RenameApplyActionView(APIView):
    def post(self, request, pk, *args, **kwargs):
        actor = actor_staff(request)
        if not actor:
            raise APIException({'detail': '未找到当前员工信息'})
        obj = RenameApplyModel.objects.filter(id=pk, openid=actor.openid, is_delete=False).first()
        if not obj or obj.status != RenameApplyModel.STATUS_PENDING:
            raise APIException({'detail': '申请不存在或已处理'})
        target = ListModel.objects.filter(id=obj.staff_id, openid=actor.openid, is_delete=False).first()
        if not target:
            raise APIException({'detail': '原账号不存在'})
        if not can_manage_staff(actor.staff_type, target.staff_type):
            raise APIException({'detail': '无权审批该改名申请'})
        action = str(request.data.get('action') or 'approve').lower()
        remark = str(request.data.get('remark') or '')
        if action in ('reject', '驳回'):
            obj.status = RenameApplyModel.STATUS_REJECTED
            obj.remark = remark or '已驳回'
            obj.approve_by = actor.staff_name
            obj.save()
            return Response({'detail': '已驳回改名申请', 'ok': True}, status=200)
        new_name = obj.new_name
        if ListModel.objects.filter(openid=actor.openid, staff_name=new_name, is_delete=False).exclude(id=target.id).exists():
            raise APIException({'detail': '新用户名已被占用'})
        old_name = target.staff_name
        with transaction.atomic():
            target.staff_name = new_name
            target.save(update_fields=['staff_name', 'update_time'])
            User.objects.filter(username=old_name).update(username=new_name)
            Users.objects.filter(name=old_name, openid=actor.openid).update(name=new_name)
            obj.status = RenameApplyModel.STATUS_APPROVED
            obj.remark = remark or '已通过'
            obj.approve_by = actor.staff_name
            obj.save()
        return Response({'detail': '已通过，用户名已更新', 'ok': True}, status=200)
