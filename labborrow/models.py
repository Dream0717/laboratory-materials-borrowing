from django.db import models


class MaterialModel(models.Model):
    STATUS_CHOICES = (
        ('in_stock', '在库'),
        ('pending_borrow', '审批中'),
        ('borrowed', '借用中'),
        ('maintenance', '维修中'),
        ('pending_resale', '转销审批中'),
        ('resold', '已转销'),
        ('pending_damage', '报损审批中'),
    )
    product_type = models.CharField(max_length=255, verbose_name='产品类型')
    product_name = models.CharField(max_length=255, verbose_name='产品名称')
    material_no = models.CharField(max_length=255, blank=True, default='', verbose_name='物料号')
    serial_no = models.CharField(max_length=255, verbose_name='序列号')
    barcode = models.CharField(max_length=512, verbose_name='业务条码')
    status = models.CharField(max_length=32, default='in_stock', choices=STATUS_CHOICES, verbose_name='状态')
    valuation = models.DecimalField(max_digits=12, decimal_places=2, default=0, verbose_name='估值')
    deposit_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0, verbose_name='应缴押金')
    location = models.CharField(max_length=255, blank=True, default='', verbose_name='存放位置')
    remark = models.CharField(max_length=512, blank=True, default='', verbose_name='备注')
    batch_no = models.CharField(max_length=64, blank=True, default='', verbose_name='入库批次号')
    creater = models.CharField(max_length=255, verbose_name='创建人')
    openid = models.CharField(max_length=255, verbose_name='Openid')
    is_delete = models.BooleanField(default=False, verbose_name='删除标记')
    create_time = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    update_time = models.DateTimeField(auto_now=True, blank=True, null=True, verbose_name='更新时间')

    class Meta:
        db_table = 'lab_material'
        verbose_name = 'Lab Material'
        verbose_name_plural = 'Lab Material'
        ordering = ['-id']
        indexes = [
            models.Index(fields=['openid', 'product_name'], name='lab_material_openid_pname_idx'),
            models.Index(fields=['openid', 'barcode']),
            models.Index(fields=['openid', 'status']),
        ]


class LabSettingsModel(models.Model):
    openid = models.CharField(max_length=255, unique=True, verbose_name='Openid')
    deposit_ratio = models.DecimalField(max_digits=5, decimal_places=4, default=0.4, verbose_name='默认押金比例')
    cloud_log_interval_minutes = models.IntegerField(default=60, verbose_name='云日志上传间隔(分钟)')
    cloud_log_enabled = models.BooleanField(default=True, verbose_name='启用云日志上传')
    cloud_log_last_upload = models.DateTimeField(blank=True, null=True, verbose_name='上次云日志上传时间')
    # SMTP 发件配置（仅发件；密码为邮箱授权码，不是系统登录密码）
    email_host = models.CharField(max_length=255, blank=True, default='', verbose_name='SMTP主机')
    email_port = models.IntegerField(default=465, verbose_name='SMTP端口')
    email_use_ssl = models.BooleanField(default=True, verbose_name='SMTP使用SSL')
    email_host_user = models.CharField(max_length=255, blank=True, default='', verbose_name='SMTP发件账号')
    email_host_password = models.CharField(max_length=1024, blank=True, default='', verbose_name='SMTP授权码（加密）')
    email_from = models.CharField(max_length=255, blank=True, default='', verbose_name='发件人显示地址')
    update_time = models.DateTimeField(auto_now=True, blank=True, null=True)

    class Meta:
        db_table = 'lab_settings'
        verbose_name = 'Lab Settings'


class EmailSentLogModel(models.Model):
    """系统发件留档（仅 system 可查看）。"""
    MAIL_TYPE_CHOICES = (
        ('due_reminder', '到期提醒'),
        ('overdue_reminder', '逾期提醒'),
        ('test', '测试邮件'),
        ('other', '其他'),
    )
    STATUS_CHOICES = (
        ('sent', '已发送'),
        ('failed', '发送失败'),
    )
    openid = models.CharField(max_length=255, verbose_name='Openid')
    mail_type = models.CharField(max_length=32, default='other', choices=MAIL_TYPE_CHOICES, verbose_name='邮件类型')
    subject = models.CharField(max_length=512, default='', verbose_name='主题')
    body = models.TextField(blank=True, default='', verbose_name='正文')
    recipients = models.CharField(max_length=1024, default='', verbose_name='收件人')
    recipient_name = models.CharField(max_length=255, blank=True, default='', verbose_name='收件人姓名')
    from_email = models.CharField(max_length=255, blank=True, default='', verbose_name='发件人')
    status = models.CharField(max_length=16, default='sent', choices=STATUS_CHOICES, verbose_name='状态')
    error_message = models.CharField(max_length=1024, blank=True, default='', verbose_name='失败原因')
    related_ids = models.CharField(max_length=512, blank=True, default='', verbose_name='关联借用单ID')
    create_time = models.DateTimeField(auto_now_add=True, verbose_name='发送时间')

    class Meta:
        db_table = 'lab_email_sent_log'
        verbose_name = 'Email Sent Log'
        ordering = ['-id']
        indexes = [
            models.Index(fields=['openid', 'create_time'], name='lab_email_s_openid_7a1c0d_idx'),
            models.Index(fields=['openid', 'mail_type'], name='lab_email_s_openid_3f8e2a_idx'),
        ]


class OperationLogModel(models.Model):
    openid = models.CharField(max_length=255, verbose_name='Openid')
    actor_staff_id = models.IntegerField(default=0, verbose_name='操作人ID')
    actor_name = models.CharField(max_length=255, default='', verbose_name='操作人')
    actor_role = models.CharField(max_length=64, default='', verbose_name='操作人角色')
    module = models.CharField(max_length=64, default='', verbose_name='模块')
    action = models.CharField(max_length=128, default='', verbose_name='动作')
    method = models.CharField(max_length=16, default='', verbose_name='HTTP方法')
    path = models.CharField(max_length=512, default='', verbose_name='请求路径')
    detail = models.TextField(blank=True, default='', verbose_name='详情')
    ip = models.CharField(max_length=64, blank=True, default='', verbose_name='IP')
    status_code = models.IntegerField(default=0, verbose_name='响应码')
    synced = models.BooleanField(default=False, verbose_name='已上传云日志')
    create_time = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')

    class Meta:
        db_table = 'lab_operation_log'
        verbose_name = 'Operation Log'
        ordering = ['-id']
        indexes = [
            models.Index(fields=['openid', 'create_time']),
            models.Index(fields=['openid', 'actor_role']),
            models.Index(fields=['synced']),
        ]


class DepositApplyModel(models.Model):
    STATUS_PENDING = 'pending'
    STATUS_APPROVED = 'approved'
    STATUS_REJECTED = 'rejected'
    material_id = models.IntegerField(verbose_name='物料ID')
    barcode = models.CharField(max_length=512, default='', verbose_name='条码')
    old_deposit = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    new_deposit = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    reason = models.CharField(max_length=512, blank=True, default='')
    status = models.CharField(max_length=16, default=STATUS_PENDING)
    applicant = models.CharField(max_length=255, default='')
    approve_by = models.CharField(max_length=255, blank=True, default='')
    remark = models.CharField(max_length=512, blank=True, default='')
    openid = models.CharField(max_length=255)
    is_delete = models.BooleanField(default=False)
    create_time = models.DateTimeField(auto_now_add=True)
    update_time = models.DateTimeField(auto_now=True, blank=True, null=True)

    class Meta:
        db_table = 'lab_deposit_apply'
        ordering = ['-id']


class BorrowModel(models.Model):
    STATUS_CHOICES = (
        ('pending_deposit', '待提交押金'),
        ('pending_approve', '待审批'),
        ('borrowed', '借用中'),
        ('pending_return', '待验收归还'),
        ('returned', '已归还'),
        ('rejected', '已驳回'),
        ('cancelled', '已取消'),
        ('converted_to_resale', '已转销'),
        ('converted_to_damage', '已报损'),
    )
    material_id = models.IntegerField(verbose_name='物料ID')
    barcode = models.CharField(max_length=512, verbose_name='业务条码')
    product_type = models.CharField(max_length=255, default='', verbose_name='产品类型')
    product_name = models.CharField(max_length=255, default='', verbose_name='产品名称')
    serial_no = models.CharField(max_length=255, default='', verbose_name='序列号')
    borrow_matter = models.CharField(max_length=255, blank=True, default='', verbose_name='借用事宜')
    use_org = models.CharField(max_length=255, blank=True, default='', verbose_name='使用单位')
    start_date = models.DateField(blank=True, null=True, verbose_name='使用开始日期')
    usage_purpose = models.CharField(max_length=512, blank=True, default='', verbose_name='用途')
    equipment_demand = models.CharField(max_length=512, blank=True, default='', verbose_name='设备需求')
    responsible_person = models.CharField(max_length=255, blank=True, default='', verbose_name='责任人')
    borrower_name = models.CharField(max_length=255, verbose_name='借用人')
    borrower_staff_id = models.IntegerField(default=0, verbose_name='借用人员工ID')
    borrower_changed = models.BooleanField(default=False, verbose_name='借用人已改非本人')
    apply_group_id = models.CharField(max_length=64, blank=True, default='', verbose_name='批量申请组号')
    due_date = models.DateField(verbose_name='应还日期')
    status = models.CharField(max_length=32, default='pending_deposit', choices=STATUS_CHOICES, verbose_name='状态')
    deposit_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0, verbose_name='应缴押金')
    deposit_screenshot = models.CharField(max_length=512, blank=True, default='', verbose_name='押金截图路径')
    deposit_payer = models.CharField(max_length=255, blank=True, default='', verbose_name='付款人')
    deposit_pay_time = models.CharField(max_length=64, blank=True, default='', verbose_name='付款时间')
    deposit_pay_account = models.CharField(max_length=255, blank=True, default='', verbose_name='付款账号/单号')
    deposit_confirmed = models.BooleanField(default=False, verbose_name='借用人已确认押金信息')
    deposit_status = models.CharField(max_length=32, default='draft', verbose_name='押金状态')
    approve_by = models.CharField(max_length=255, blank=True, default='', verbose_name='审批人')
    approve_remark = models.CharField(max_length=512, blank=True, default='', verbose_name='审批意见')
    return_remark = models.CharField(max_length=512, blank=True, default='', verbose_name='归还验收备注')
    refund_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0, verbose_name='退还金额')
    refund_confirmed = models.BooleanField(default=False, verbose_name='借用人已确认押金到账')
    extend_count = models.IntegerField(default=0, verbose_name='延期次数')
    extend_requested_days = models.IntegerField(default=0, verbose_name='申请延期天数')
    extend_request_status = models.CharField(max_length=16, default='', blank=True, verbose_name='延期申请状态')
    extend_request_remark = models.CharField(max_length=512, default='', blank=True, verbose_name='延期申请备注')
    due_reminder_last_sent = models.DateField(blank=True, null=True, verbose_name='最近应还提醒日期')
    creater = models.CharField(max_length=255, verbose_name='创建人')
    openid = models.CharField(max_length=255, verbose_name='Openid')
    is_delete = models.BooleanField(default=False, verbose_name='删除标记')
    create_time = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    update_time = models.DateTimeField(auto_now=True, blank=True, null=True, verbose_name='更新时间')

    class Meta:
        db_table = 'lab_borrow'
        verbose_name = 'Lab Borrow'
        verbose_name_plural = 'Lab Borrow'
        ordering = ['-id']


class SuggestionTodoModel(models.Model):
    STATUS_PENDING = 'pending'
    STATUS_DONE = 'done'
    STATUS_CHOICES = (
        (STATUS_PENDING, '待办'),
        (STATUS_DONE, '已办理'),
    )
    openid = models.CharField(max_length=255, verbose_name='Openid')
    content = models.TextField(verbose_name='建议内容')
    attachment = models.FileField(upload_to='todo_attachments/%Y/%m', blank=True, null=True, verbose_name='附件')
    submitter_name = models.CharField(max_length=255, default='', verbose_name='提交人')
    submitter_staff_id = models.IntegerField(default=0, verbose_name='提交人员工ID')
    status = models.CharField(max_length=16, default=STATUS_PENDING, choices=STATUS_CHOICES, verbose_name='状态')
    handled_by = models.CharField(max_length=255, blank=True, default='', verbose_name='办理人')
    handled_time = models.DateTimeField(blank=True, null=True, verbose_name='办理时间')
    handle_remark = models.CharField(max_length=512, blank=True, default='', verbose_name='办理备注')
    is_delete = models.BooleanField(default=False, verbose_name='删除标记')
    create_time = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    update_time = models.DateTimeField(auto_now=True, blank=True, null=True, verbose_name='更新时间')

    class Meta:
        db_table = 'lab_suggestion_todo'
        verbose_name = 'Suggestion Todo'
        ordering = ['-id']
        indexes = [
            models.Index(fields=['openid', 'status']),
            models.Index(fields=['openid', 'create_time']),
        ]


class ProductDemandModel(models.Model):
    STATUS_PENDING = 'pending'
    STATUS_PURCHASED = 'purchased'
    STATUS_REJECTED = 'rejected'
    STATUS_CHOICES = (
        (STATUS_PENDING, '待处理'),
        (STATUS_PURCHASED, '已购买'),
        (STATUS_REJECTED, '已驳回'),
    )

    openid = models.CharField(max_length=255, verbose_name='租户')
    submitter_staff_id = models.IntegerField(default=0, verbose_name='提交人ID')
    submitter_name = models.CharField(max_length=255, default='', verbose_name='提交人')
    submitter_role = models.CharField(max_length=64, default='', verbose_name='提交人角色')
    recipient_role = models.CharField(max_length=64, default='', verbose_name='处理角色')
    product_name = models.CharField(max_length=255, verbose_name='产品名称')
    purpose = models.TextField(verbose_name='产品作用')
    price = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True, verbose_name='产品价格')
    product_link = models.URLField(max_length=1024, blank=True, default='', verbose_name='产品链接')
    status = models.CharField(max_length=16, choices=STATUS_CHOICES, default=STATUS_PENDING, verbose_name='状态')
    reviewed_by = models.CharField(max_length=255, blank=True, default='', verbose_name='处理人')
    reviewed_time = models.DateTimeField(blank=True, null=True, verbose_name='处理时间')
    review_remark = models.CharField(max_length=512, blank=True, default='', verbose_name='处理备注')
    is_delete = models.BooleanField(default=False, verbose_name='删除标记')
    create_time = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    update_time = models.DateTimeField(auto_now=True, blank=True, null=True, verbose_name='更新时间')

    class Meta:
        db_table = 'lab_product_demand'
        verbose_name = 'Product Demand'
        ordering = ['-id']
        indexes = [
            models.Index(fields=['openid', 'recipient_role', 'status']),
            models.Index(fields=['openid', 'submitter_staff_id', 'create_time']),
        ]


class ResaleModel(models.Model):
    STATUS_CHOICES = (('pending', '待审批'), ('approved', '已通过'), ('rejected', '已驳回'))
    SOURCE_STOCK = 'stock'
    SOURCE_BORROW = 'borrow'
    material_id = models.IntegerField(verbose_name='物料ID')
    borrow_id = models.IntegerField(default=0, verbose_name='借用单ID')
    applicant_staff_id = models.IntegerField(default=0, verbose_name='申请人员工ID')
    applicant_name = models.CharField(max_length=255, default='')
    customer_name = models.CharField(max_length=255, default='', blank=True, verbose_name='客户名称')
    reason = models.CharField(max_length=512, default='', blank=True)
    source = models.CharField(max_length=16, default=SOURCE_STOCK, blank=True, verbose_name='来源')
    attachments = models.JSONField(default=list, blank=True)
    status = models.CharField(max_length=16, choices=STATUS_CHOICES, default='pending')
    review_remark = models.CharField(max_length=512, default='', blank=True)
    openid = models.CharField(max_length=255)
    is_delete = models.BooleanField(default=False)
    create_time = models.DateTimeField(auto_now_add=True)
    update_time = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'lab_resale'
        ordering = ['-id']


class DamageModel(models.Model):
    """借用行报损申请：技术/销售需审批，管理员提交直接通过；无需附件。"""
    STATUS_CHOICES = (('pending', '待审批'), ('approved', '已通过'), ('rejected', '已驳回'))
    material_id = models.IntegerField(verbose_name='物料ID')
    borrow_id = models.IntegerField(default=0, verbose_name='借用单ID')
    applicant_staff_id = models.IntegerField(default=0, verbose_name='申请人员工ID')
    applicant_name = models.CharField(max_length=255, default='')
    reason = models.CharField(max_length=512, default='', blank=True, verbose_name='报损原因')
    status = models.CharField(max_length=16, choices=STATUS_CHOICES, default='pending')
    review_remark = models.CharField(max_length=512, default='', blank=True)
    openid = models.CharField(max_length=255)
    is_delete = models.BooleanField(default=False)
    create_time = models.DateTimeField(auto_now_add=True)
    update_time = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'lab_damage'
        ordering = ['-id']
        indexes = [
            models.Index(fields=['openid', 'status'], name='lab_damage_openid_status_idx'),
        ]
