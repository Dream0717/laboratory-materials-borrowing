from userprofile.models import Users
from rest_framework.exceptions import APIException

class Authtication(object):
    def authenticate(self, request):
        path = request.path or ''
        public_exact = {
            '/api/docs/', '/api/debug/', '/api/',
            '/staff/public/tenant/', '/staff/apply/',
            '/login/', '/register/',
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
                    raise APIException({"detail": "用户不存在"})
                # 同一 openid 多账号：优先按 Operator(员工ID) 对应的 HikLink 匹配资料
                operator = request.META.get('HTTP_OPERATOR') or 0
                try:
                    operator = int(operator)
                except Exception:
                    operator = 0
                user = None
                if operator:
                    try:
                        from staff.models import ListModel as Staff
                        staff = Staff.objects.filter(id=operator, openid=str(token), is_delete=False).first()
                        if staff:
                            user = qs.filter(name=staff.staff_name).first()
                    except Exception:
                        user = None
                if not user:
                    user = qs.filter(developer=True).first() or qs.first()
                # 单设备互锁：写操作校验 session；读操作放行，避免列表被旧 session 打空
                session = request.META.get('HTTP_SESSION') or ''
                if session and user and user.t_code and session != user.t_code:
                    method = (request.method or 'GET').upper()
                    if method not in ('GET', 'HEAD', 'OPTIONS'):
                        raise APIException({"detail": "账号已在其他设备登录，请重新登录"})
                return (True, user)
            else:
                raise APIException({"detail": "请在请求头中添加 Token"})

    def authenticate_header(self, request):
        pass
