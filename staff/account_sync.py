"""员工账号与 Django 登录账号的联动。"""
from django.contrib.auth.models import User
from django.utils import timezone

from userprofile.models import Users
from utils.md5 import Md5

from .roles import MASTER, normalize_role


def ensure_login_user(hiklink, password, openid, developer=False, password_is_hashed=False):
    """创建或更新可用于密码登录的 Django 用户 + 资料。"""
    hiklink = str(hiklink or '').strip()
    password = str(password or '').strip()
    if not hiklink or not password:
        raise ValueError('账号或密码为空')

    if User.objects.filter(username=hiklink).exists():
        dj = User.objects.get(username=hiklink)
        if password_is_hashed:
            dj.password = password
        else:
            dj.set_password(password)
        dj.is_active = True
        dj.save()
    else:
        if password_is_hashed:
            dj = User.objects.create(username=hiklink, password=password)
        else:
            dj = User.objects.create_user(username=hiklink, password=password)

    profile = Users.objects.filter(user_id=dj.id).first()
    if profile:
        profile.name = hiklink
        profile.openid = openid
        profile.is_delete = False
        profile.developer = bool(developer)
        profile.save()
    else:
        master_profile = Users.objects.filter(openid=openid, developer=True, is_delete=False).first()
        Users.objects.create(
            user_id=dj.id,
            name=hiklink,
            openid=openid,
            appid=Md5.md5(hiklink + ('master' if developer else 'user')),
            t_code=Md5.md5(str(timezone.now())),
            developer=bool(developer),
            link_to=not developer,
            link_to_id=(master_profile.id if (not developer and master_profile) else 0),
        )
    return dj


def disable_login_user(staff_obj):
    """员工删除后，禁用其登录能力（写库）。"""
    hiklink = staff_obj.staff_name
    openid = staff_obj.openid
    User.objects.filter(username=hiklink).update(is_active=False)
    Users.objects.filter(name=hiklink, openid=openid).update(is_delete=True)


def soft_delete_staff(staff_obj):
    if normalize_role(staff_obj.staff_type) == MASTER:
        raise ValueError('不能删除总管账号')
    staff_obj.is_delete = True
    staff_obj.is_lock = True
    staff_obj.save(update_fields=['is_delete', 'is_lock', 'update_time'])
    disable_login_user(staff_obj)
    return staff_obj
