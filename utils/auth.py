import hmac

from userprofile.models import Users
from rest_framework.exceptions import AuthenticationFailed


class Authtication(object):
    def authenticate(self, request):
        path = request.path or ''
        public_exact = {
            '/api/docs/', '/api/debug/', '/api/',
            '/staff/public/tenant/', '/staff/apply/',
            '/login/',
        }
        if (
            path == '/labborrow/material/product_overview/'
            and (request.method or '').upper() == 'GET'
            and not request.META.get('HTTP_TOKEN')
        ):
            return (False, None)
        if path in public_exact or path.startswith('/staff/public/'):
            return (False, None)
        else:
            token = request.META.get('HTTP_TOKEN')
            if token:
                qs = Users.objects.filter(openid__exact=str(token), is_delete=False)
                if not qs.exists():
                    raise AuthenticationFailed(detail='用户不存在')
                # 同一 openid 多账号：会话令牌优先绑定当前登录人，避免串到 developer/总管
                session = request.META.get('HTTP_SESSION') or ''
                if not session:
                    # 非按时间过期：本地缺会话令牌，或已被清空
                    raise AuthenticationFailed('登录会话无效，请重新登录')
                user = None
                for candidate in qs.iterator():
                    if candidate.t_code and hmac.compare_digest(session, candidate.t_code):
                        user = candidate
                        break
                if not user:
                    # 单设备互锁：同账号在其他处登录会刷新 t_code，旧会话立刻失效（无闲置超时）
                    raise AuthenticationFailed('登录已失效（账号可能已在其他设备登录），请重新登录')
                # Operator 仅作校验：必须指向同一登录账号的员工，防止请求头伪造切换身份
                operator = request.META.get('HTTP_OPERATOR') or 0
                try:
                    operator = int(operator)
                except Exception:
                    operator = 0
                if operator:
                    try:
                        from staff.models import ListModel as Staff
                        staff = Staff.objects.filter(id=operator, openid=str(token), is_delete=False).first()
                        if staff and staff.staff_name and staff.staff_name != user.name:
                            raise AuthenticationFailed('登录账号与操作员不匹配，请重新登录')
                    except AuthenticationFailed:
                        raise
                    except Exception:
                        pass
                return (True, user)
            else:
                raise AuthenticationFailed('请先登录')

    def authenticate_header(self, request):
        return 'Token'
