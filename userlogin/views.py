from django.http import JsonResponse
from utils.fbmsg import FBMsg
from django.contrib import auth
from django.contrib.auth.models import User
import json
import secrets
from userprofile.models import Users
from staff.models import ListModel as staff


def _login_error(ip, name, msg, code='1011'):
    err_ret = FBMsg.err_ret()
    err_ret['code'] = code
    err_ret['msg'] = msg
    err_ret['detail'] = msg  # 供前端 axios 统一错误提取
    err_ret['ip'] = ip
    err_ret['data'] = {'name': name}
    return JsonResponse(err_ret, status=400)


def login(request, *args, **kwargs):
    try:
        post_data = json.loads(request.body.decode() or '{}')
    except Exception:
        return _login_error('', '', '请求格式错误', code='1010')

    data = {
        "name": str(post_data.get('name') or '').strip(),
        "password": str(post_data.get('password') or ''),
    }
    ip = request.META.get('HTTP_X_FORWARDED_FOR') if request.META.get(
        'HTTP_X_FORWARDED_FOR') else request.META.get('REMOTE_ADDR')

    if not data['name'] or not data['password']:
        return _login_error(ip, data['name'], '请输入账号和密码')

    if not User.objects.filter(username=data['name']).exists():
        return _login_error(ip, data['name'], '账号不存在或已删除')

    user = auth.authenticate(username=data['name'], password=data['password'])
    if user is None or not user.is_active:
        return _login_error(ip, data['name'], '密码错误或账号已停用')

    user_detail = Users.objects.filter(user_id=user.id, is_delete=False).first()
    if not user_detail:
        return _login_error(ip, data['name'], '账号资料已删除，无法登录')

    staff_obj = staff.objects.filter(
        openid=user_detail.openid,
        staff_name=str(user_detail.name),
        is_delete=False,
    ).first()
    if not staff_obj:
        return _login_error(ip, data['name'], '员工账号已删除，无法登录')
    if staff_obj.is_lock:
        return _login_error(ip, data['name'], '账号已锁定，请联系总管/管理员')

    # 单设备互锁：每次登录刷新会话令牌，旧设备失效
    session_token = secrets.token_urlsafe(32)
    user_detail.t_code = session_token
    user_detail.ip = ip or ''
    user_detail.save(update_fields=['t_code', 'ip', 'update_time'])

    auth.login(request, user)
    ret = FBMsg.ret()
    ret['ip'] = ip
    from staff.roles import is_manager_role, role_label
    staff_type = staff_obj.staff_type
    is_manager = is_manager_role(staff_type)
    ret['data'] = {
        "name": data['name'],
        "openid": user_detail.openid,
        "user_id": staff_obj.id,
        "staff_type": staff_type,
        "staff_type_label": role_label(staff_type),
        "is_manager": is_manager,
        "login_mode": 'admin' if is_manager else 'user',
        "real_name": staff_obj.real_name or '',
        "session": session_token,
    }
    return JsonResponse(ret)
