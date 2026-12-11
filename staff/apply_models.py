from django.db import models


class RegisterApplyModel(models.Model):
    APPLY_ADMIN = 'admin'
    APPLY_USER = 'user'
    STATUS_PENDING = 'pending'
    STATUS_APPROVED = 'approved'
    STATUS_REJECTED = 'rejected'

    apply_type = models.CharField(max_length=16, verbose_name='申请类型')  # admin / user
    staff_type = models.CharField(max_length=64, verbose_name='职位')  # Admin / Sales / Technical
    hiklink = models.CharField(max_length=255, verbose_name='HikLink账号')
    real_name = models.CharField(max_length=255, verbose_name='姓名')
    email = models.EmailField(max_length=254, blank=True, default='', verbose_name='邮箱')
    password = models.CharField(max_length=255, blank=True, default='', verbose_name='注册密码哈希')
    openid = models.CharField(max_length=255, verbose_name='所属租户openid')
    status = models.CharField(max_length=16, default=STATUS_PENDING, verbose_name='状态')
    remark = models.CharField(max_length=512, blank=True, default='', verbose_name='审批意见')
    approve_by = models.CharField(max_length=255, blank=True, default='', verbose_name='审批人')
    is_delete = models.BooleanField(default=False)
    create_time = models.DateTimeField(auto_now_add=True)
    update_time = models.DateTimeField(auto_now=True, blank=True, null=True)

    class Meta:
        db_table = 'staff_register_apply'
        ordering = ['-id']


class RenameApplyModel(models.Model):
    STATUS_PENDING = 'pending'
    STATUS_APPROVED = 'approved'
    STATUS_REJECTED = 'rejected'

    staff_id = models.IntegerField(verbose_name='员工ID')
    old_name = models.CharField(max_length=255, verbose_name='原用户名')
    new_name = models.CharField(max_length=255, verbose_name='新用户名')
    applicant_name = models.CharField(max_length=255, blank=True, default='')
    openid = models.CharField(max_length=255)
    status = models.CharField(max_length=16, default=STATUS_PENDING)
    remark = models.CharField(max_length=512, blank=True, default='')
    approve_by = models.CharField(max_length=255, blank=True, default='')
    is_delete = models.BooleanField(default=False)
    create_time = models.DateTimeField(auto_now_add=True)
    update_time = models.DateTimeField(auto_now=True, blank=True, null=True)

    class Meta:
        db_table = 'staff_rename_apply'
        ordering = ['-id']
