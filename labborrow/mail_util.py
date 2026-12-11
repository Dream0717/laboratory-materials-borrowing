"""SMTP 发件配置读取与发送（优先库内配置，其次环境变量）。

兼容 Python 3.12+：不走 Django SMTP backend（其仍会传已移除的 keyfile/certfile）。
"""
import smtplib
import ssl
import base64
import hashlib
from email.message import EmailMessage

from cryptography.fernet import Fernet
from django.conf import settings as dj_settings


SMTP_SECRET_PREFIX = 'enc:v1:'


def encrypt_smtp_password(password):
    """Encrypt SMTP credentials at rest using the deployment SECRET_KEY."""
    password = str(password or '')
    if not password or password.startswith(SMTP_SECRET_PREFIX):
        return password
    derived_key = hashlib.sha256(
        (dj_settings.SECRET_KEY + ':labborrow:smtp:v1').encode('utf-8')
    ).digest()
    fernet_key = base64.urlsafe_b64encode(derived_key)
    return SMTP_SECRET_PREFIX + Fernet(fernet_key).encrypt(password.encode('utf-8')).decode('ascii')


def decrypt_smtp_password(password):
    password = str(password or '')
    if not password.startswith(SMTP_SECRET_PREFIX):
        return password
    derived_key = hashlib.sha256(
        (dj_settings.SECRET_KEY + ':labborrow:smtp:v1').encode('utf-8')
    ).digest()
    fernet_key = base64.urlsafe_b64encode(derived_key)
    token = password[len(SMTP_SECRET_PREFIX):].encode('ascii')
    return Fernet(fernet_key).decrypt(token).decode('utf-8')


def normalize_ssl_tls(port, use_ssl):
    """按端口纠正 SSL/TLS：465 必须 SSL，587 用 STARTTLS。"""
    try:
        port = int(port or 465)
    except Exception:
        port = 465
    if port == 465:
        return True, False  # use_ssl, use_tls
    if port == 587:
        return False, True
    use_ssl = bool(use_ssl)
    return use_ssl, (not use_ssl)


def get_smtp_config(openid=None):
    """返回统一 SMTP 配置字典。"""
    cfg = {
        'email_host': (getattr(dj_settings, 'EMAIL_HOST', '') or 'smtp.qq.com').strip(),
        'email_port': int(getattr(dj_settings, 'EMAIL_PORT', 465) or 465),
        'email_use_ssl': bool(getattr(dj_settings, 'EMAIL_USE_SSL', True)),
        'email_host_user': (getattr(dj_settings, 'EMAIL_HOST_USER', '') or '').strip(),
        'email_host_password': (getattr(dj_settings, 'EMAIL_HOST_PASSWORD', '') or '').strip(),
        'email_from': (getattr(dj_settings, 'DEFAULT_FROM_EMAIL', '') or '').strip(),
        'source': 'env',
    }
    if openid:
        try:
            from .models import LabSettingsModel
            obj = LabSettingsModel.objects.filter(openid=openid).first()
            if obj and (obj.email_host_user or obj.email_host_password or obj.email_host):
                if obj.email_host:
                    cfg['email_host'] = obj.email_host.strip()
                if obj.email_port:
                    cfg['email_port'] = int(obj.email_port)
                cfg['email_use_ssl'] = bool(obj.email_use_ssl)
                if obj.email_host_user:
                    cfg['email_host_user'] = obj.email_host_user.strip()
                if obj.email_host_password:
                    cfg['email_host_password'] = decrypt_smtp_password(obj.email_host_password.strip())
                if obj.email_from:
                    cfg['email_from'] = obj.email_from.strip()
                cfg['source'] = 'db'
        except Exception:
            pass
    use_ssl, _ = normalize_ssl_tls(cfg['email_port'], cfg['email_use_ssl'])
    cfg['email_use_ssl'] = use_ssl
    if not cfg['email_from']:
        cfg['email_from'] = cfg['email_host_user']
    cfg['configured'] = bool(cfg['email_host_user'] and cfg['email_host_password'])
    return cfg


def _save_sent_log(
    openid,
    subject,
    message,
    recipients,
    from_email,
    status,
    mail_type='other',
    recipient_name='',
    related_ids='',
    error_message='',
):
    if not openid:
        return
    try:
        from .models import EmailSentLogModel
        EmailSentLogModel.objects.create(
            openid=openid,
            mail_type=mail_type or 'other',
            subject=subject or '',
            body=message or '',
            recipients=', '.join(recipients or []),
            recipient_name=recipient_name or '',
            from_email=from_email or '',
            status=status,
            error_message=(error_message or '')[:1000],
            related_ids=related_ids or '',
        )
    except Exception:
        # 留档失败不影响发信主流程
        pass


def send_smtp_mail(
    openid,
    subject,
    message,
    recipient_list,
    fail_silently=False,
    mail_type='other',
    recipient_name='',
    related_ids='',
    archive=True,
):
    cfg = get_smtp_config(openid)
    if not cfg['configured']:
        err = ValueError('SMTP 未配置：请填写发件账号与授权码')
        if archive:
            _save_sent_log(
                openid, subject, message, recipient_list or [], cfg.get('email_from') or '',
                'failed', mail_type=mail_type, recipient_name=recipient_name,
                related_ids=related_ids, error_message=str(err),
            )
        if fail_silently:
            return 0
        raise err
    recipients = [str(x).strip() for x in (recipient_list or []) if str(x).strip()]
    if not recipients:
        err = ValueError('收件人为空')
        if archive:
            _save_sent_log(
                openid, subject, message, [], cfg.get('email_from') or '',
                'failed', mail_type=mail_type, recipient_name=recipient_name,
                related_ids=related_ids, error_message=str(err),
            )
        if fail_silently:
            return 0
        raise err

    use_ssl, use_tls = normalize_ssl_tls(cfg['email_port'], cfg['email_use_ssl'])
    from_email = cfg['email_from'] or cfg['email_host_user']
    msg = EmailMessage()
    msg['Subject'] = subject
    msg['From'] = from_email
    msg['To'] = ', '.join(recipients)
    msg.set_content(message or '')

    context = ssl.create_default_context()
    try:
        if use_ssl:
            # Python 3.12 SMTP_SSL 已移除 keyfile/certfile 参数
            with smtplib.SMTP_SSL(cfg['email_host'], cfg['email_port'], context=context, timeout=30) as server:
                server.login(cfg['email_host_user'], cfg['email_host_password'])
                server.send_message(msg)
        else:
            with smtplib.SMTP(cfg['email_host'], cfg['email_port'], timeout=30) as server:
                server.ehlo()
                if use_tls:
                    server.starttls(context=context)
                    server.ehlo()
                server.login(cfg['email_host_user'], cfg['email_host_password'])
                server.send_message(msg)
    except Exception as e:
        if archive:
            _save_sent_log(
                openid, subject, message, recipients, from_email,
                'failed', mail_type=mail_type, recipient_name=recipient_name,
                related_ids=related_ids, error_message=str(e),
            )
        if fail_silently:
            return 0
        raise
    if archive:
        _save_sent_log(
            openid, subject, message, recipients, from_email,
            'sent', mail_type=mail_type, recipient_name=recipient_name,
            related_ids=related_ids,
        )
    return len(recipients)


def format_due_reminder_body(borrower_name, borrow_date_text, product_names_text, due_date_text):
    """即将到期提醒正文（日期到天；归还截至应还日当天晚上）。"""
    name = (borrower_name or '').strip() or '用户'
    return (
        f'尊敬的{name}您好：\n'
        f'        您于{borrow_date_text}借用的{product_names_text}将于{due_date_text}当天晚上到期，'
        f'请您按时归还，若需要延期，请提交延期申请，谢谢您的配合。\n'
        f'        注：该邮件由系统自动发送，无需回复。'
    )


def format_overdue_reminder_body(borrower_name, borrow_date_text, product_names_text, due_date_text, overdue_days):
    """逾期提醒正文（最多逾期3天，逾期期间每天发送）。"""
    name = (borrower_name or '').strip() or '用户'
    days = int(overdue_days or 1)
    return (
        f'尊敬的{name}您好：\n'
        f'        您于{borrow_date_text}借用的{product_names_text}已于{due_date_text}当天晚上到期，'
        f'目前已逾期{days}天，请您尽快归还，若需要延期，请提交延期申请，谢谢您的配合。\n'
        f'        注：该邮件由系统自动发送，无需回复。'
    )
