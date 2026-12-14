import json
import logging
from django.db.models import Q
from staff.roles import USER_ROLES, MASTER, ADMIN, normalize_role

logger = logging.getLogger(__name__)


def write_op_log(
    *,
    openid,
    actor_staff_id=0,
    actor_name='',
    actor_role='',
    module='',
    action='',
    method='',
    path='',
    detail='',
    ip='',
    status_code=0,
):
    from .models import OperationLogModel
    try:
        if isinstance(detail, (dict, list)):
            detail = json.dumps(detail, ensure_ascii=False)[:4000]
        else:
            detail = str(detail or '')[:4000]
        OperationLogModel.objects.create(
            openid=openid or '',
            actor_staff_id=int(actor_staff_id or 0),
            actor_name=str(actor_name or '')[:255],
            actor_role=normalize_role(actor_role) or str(actor_role or '')[:64],
            module=str(module or '')[:64],
            action=str(action or '')[:128],
            method=str(method or '')[:16],
            path=str(path or '')[:512],
            detail=detail,
            ip=str(ip or '')[:64],
            status_code=int(status_code or 0),
            synced=False,
        )
    except Exception:
        logger.exception('Failed to persist operation log for %s %s', method, path)


def write_request_op_log(request, action='', module='', detail='', status_code=0):
    from staff.apply_views import actor_staff
    actor = None
    try:
        actor = actor_staff(request)
    except Exception:
        actor = None
    openid = ''
    if getattr(request, 'auth', None) is not None:
        openid = getattr(request.auth, 'openid', '') or ''
    ip = request.META.get('HTTP_X_FORWARDED_FOR') or request.META.get('REMOTE_ADDR') or ''
    if isinstance(ip, str) and ',' in ip:
        ip = ip.split(',')[0].strip()
    write_op_log(
        openid=openid,
        actor_staff_id=getattr(actor, 'id', 0) if actor else int(request.META.get('HTTP_OPERATOR') or 0),
        actor_name=(getattr(actor, 'staff_name', '') if actor else '') or str(request.META.get('HTTP_OPERATOR') or ''),
        actor_role=getattr(actor, 'staff_type', '') if actor else '',
        module=module or _guess_module(request.path),
        action=action or f'{request.method} {request.path}',
        method=request.method,
        path=request.path,
        detail=detail,
        ip=ip,
        status_code=status_code,
    )


def _guess_module(path):
    path = path or ''
    if '/labborrow/' in path:
        return 'labborrow'
    if '/staff/' in path:
        return 'staff'
    if '/login' in path:
        return 'auth'
    return 'system'


def filter_logs_for_actor(qs, actor):
    """总管看全部；管理员看用户日志+自己；普通用户无权。"""
    if not actor:
        return qs.none()
    role = normalize_role(actor.staff_type)
    if role == MASTER:
        return qs
    if role == ADMIN:
        return qs.filter(Q(actor_role__in=[*USER_ROLES, 'external']) | Q(actor_staff_id=actor.id))
    return qs.none()
