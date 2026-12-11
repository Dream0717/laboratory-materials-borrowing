# 角色常量（库内英文码）与中文展示
MASTER = 'Master'
ADMIN = 'Admin'
SALES = 'Sales'
TECHNICAL = 'Technical'

ROLE_LABELS = {
    MASTER: 'system',
    ADMIN: '管理员',
    SALES: '销售',
    TECHNICAL: '技术',
}

# 兼容历史中文称呼
LABEL_ALIASES = {
    '总管': MASTER,
    '管理员': ADMIN,
    '销售': SALES,
    '技术': TECHNICAL,
    'system': MASTER,
}

LABEL_TO_ROLE = {v: k for k, v in ROLE_LABELS.items()}
LABEL_TO_ROLE.update(LABEL_ALIASES)

# 用户端可选职位
USER_ROLES = (SALES, TECHNICAL)

# 管理员可添加
ADMIN_CAN_CREATE = (SALES, TECHNICAL)

# 总管可添加
MASTER_CAN_CREATE = (ADMIN, SALES, TECHNICAL)

# 可密码登录（管理员登入页）
PASSWORD_LOGIN_ROLES = (MASTER, ADMIN)


def role_label(code):
    return ROLE_LABELS.get(code, code)


def normalize_role(value):
    if not value:
        return ''
    value = str(value).strip()
    if value in ROLE_LABELS:
        return value
    return LABEL_TO_ROLE.get(value, value)


def can_create_role(actor_role, target_role):
    actor = normalize_role(actor_role)
    target = normalize_role(target_role)
    if actor == MASTER:
        return target in MASTER_CAN_CREATE
    if actor == ADMIN:
        return target in ADMIN_CAN_CREATE
    return False


def can_approve_admin_apply(actor_role):
    return normalize_role(actor_role) == MASTER


def can_approve_user_apply(actor_role):
    return normalize_role(actor_role) in (MASTER, ADMIN)


ROLE_RANK = {
    MASTER: 3,
    ADMIN: 2,
    SALES: 1,
    TECHNICAL: 1,
}


def role_rank(role):
    return ROLE_RANK.get(normalize_role(role), 0)


def can_manage_staff(actor_role, target_role):
    """仅可管理下级：总管>管理员>销售/技术；同级/上级不可操作。"""
    a = role_rank(actor_role)
    t = role_rank(target_role)
    return a > 0 and t > 0 and a > t


def is_manager_role(role):
    return normalize_role(role) in (MASTER, ADMIN)
