import logging

from .action_desc import describe_operation
from .oplog import write_op_log, _guess_module

logger = logging.getLogger(__name__)

WATCH_PREFIXES = (
    '/labborrow/',
    '/staff/',
    '/login/',
)
SKIP_PATH_PARTS = (
    '/oplog/',
)


def _resolve_actor(request):
    token = request.META.get('HTTP_TOKEN') or ''
    operator = request.META.get('HTTP_OPERATOR') or 0
    try:
        operator = int(operator)
    except Exception:
        operator = 0
    if not token:
        return '', 0, '', ''
    try:
        from staff.models import ListModel as Staff
        staff = None
        if operator:
            staff = Staff.objects.filter(id=operator, openid=str(token), is_delete=False).first()
        if not staff:
            staff = Staff.objects.filter(openid=str(token), is_delete=False).order_by('id').first()
        if staff:
            return staff.openid, staff.id, staff.staff_name, staff.staff_type
        return '', 0, '', ''
    except Exception:
        logger.exception('Unable to resolve operation-log actor')
        return '', 0, '', ''


def _ip(request):
    ip = request.META.get('HTTP_X_FORWARDED_FOR') or request.META.get('REMOTE_ADDR') or ''
    if isinstance(ip, str) and ',' in ip:
        ip = ip.split(',')[0].strip()
    return ip


class OperationLogMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        try:
            method = (request.method or '').upper()
            if method not in ('POST', 'PUT', 'PATCH', 'DELETE'):
                return response
            path = request.path or ''
            if not any(path.startswith(p) for p in WATCH_PREFIXES):
                return response
            if any(p in path for p in SKIP_PATH_PARTS):
                return response

            # 注册申请使用公开 endpoint，openid 从请求体拿并由后续 handler 校验租户。
            if path.startswith('/staff/apply/'):
                try:
                    import json
                    body = json.loads(request.body.decode('utf-8') or '{}')
                    from staff.apply_views import get_master_openid
                    openid = get_master_openid()
                    name = str(body.get('name') or '')
                except Exception:
                    logger.exception('Unable to parse registration request for operation log')
                    openid = ''
                    name = ''
                action, detail = describe_operation(request, getattr(response, 'status_code', 0), response=response)
                if openid:
                    write_op_log(openid=openid, actor_name=name, actor_role='external', module='staff',
                                 action=action, method=method, path=path, detail=detail,
                                 ip=_ip(request), status_code=getattr(response, 'status_code', 0))
                return response

            openid, staff_id, name, role = _resolve_actor(request)
            status_code = getattr(response, 'status_code', 0)
            action, detail = describe_operation(request, status_code, response=response)

            if path.startswith('/login/'):
                try:
                    import json
                    body = json.loads(request.body.decode() or '{}')
                    name = str(body.get('name') or name or '')
                    if not openid and name:
                        from userprofile.models import Users
                        profile = Users.objects.filter(name=name, is_delete=False).order_by('-developer', '-id').first()
                        if profile:
                            openid = profile.openid
                            staff = None
                            try:
                                from staff.models import ListModel
                                staff = ListModel.objects.filter(
                                    openid=openid, staff_name=name, is_delete=False
                                ).first()
                            except Exception:
                                staff = None
                            if staff:
                                staff_id = staff.id
                                role = staff.staff_type
                except Exception:
                    logger.exception('Unable to resolve login actor for operation log')
                write_op_log(
                    openid=openid,
                    actor_staff_id=staff_id,
                    actor_name=name,
                    actor_role=role,
                    module='auth',
                    action=action,
                    method=method,
                    path=path,
                    detail=detail,
                    ip=_ip(request),
                    status_code=status_code,
                )
                return response

            if not openid and not staff_id:
                return response

            write_op_log(
                openid=openid,
                actor_staff_id=staff_id,
                actor_name=name,
                actor_role=role,
                module=_guess_module(path),
                action=action,
                method=method,
                path=path,
                detail=detail,
                ip=_ip(request),
                status_code=status_code,
            )
        except Exception:
            logger.exception('Unable to record operation log for %s %s', request.method, request.path)
        return response
