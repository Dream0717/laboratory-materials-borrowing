from collections import defaultdict
from datetime import timedelta

from django.core.management.base import BaseCommand
from django.utils import timezone

from labborrow.mail_util import (
    format_due_reminder_body,
    format_overdue_reminder_body,
    send_smtp_mail,
)
from labborrow.models import BorrowModel
from staff.models import ListModel


def _fmt_date(value):
    """仅精确到天。"""
    if not value:
        return ''
    if hasattr(value, 'date'):
        value = timezone.localtime(value).date() if timezone.is_aware(value) else value.date()
    return value.strftime('%Y-%m-%d')


def _product_label(row):
    name = (row.product_name or '').strip() or '未命名产品'
    serial = (row.serial_no or '').strip()
    if serial:
        return f'{name}（{serial}）'
    return name


class Command(BaseCommand):
    help = (
        '发送借用到期/逾期提醒：应还日前3天至应还日提醒即将到期；'
        '逾期后每天提醒，最多逾期3天'
    )

    def handle(self, *args, **options):
        today = timezone.now().date()
        # 即将到期：今天～今天+3；逾期：昨天～今天-3（最多逾期3天）
        soon_end = today + timedelta(days=3)
        overdue_start = today - timedelta(days=3)

        rows = list(BorrowModel.objects.filter(
            status='borrowed',
            is_delete=False,
            due_date__gte=overdue_start,
            due_date__lte=soon_end,
        ).exclude(due_reminder_last_sent=today).order_by('id'))

        groups = defaultdict(list)
        for row in rows:
            key = (row.openid, row.borrower_staff_id, row.due_date)
            groups[key].append(row)

        sent = 0
        for (openid, staff_id, due_date), items in groups.items():
            staff = ListModel.objects.filter(id=staff_id, openid=openid, is_delete=False).first()
            if not staff or not (staff.email or '').strip():
                continue

            overdue_days = (today - due_date).days
            # due_date 当天及之前：即将到期；之后 1～3 天：逾期提醒；超过 3 天不发
            if overdue_days > 3:
                continue
            is_overdue = overdue_days >= 1

            borrower_name = (
                (staff.real_name or '').strip()
                or (items[0].borrower_name or '').strip()
                or (staff.staff_name or '').strip()
                or '用户'
            )
            products_text = '、'.join(_product_label(r) for r in items)

            borrow_dates = []
            for r in items:
                if r.create_time:
                    borrow_dates.append(_fmt_date(r.create_time))
                elif r.start_date:
                    borrow_dates.append(_fmt_date(r.start_date))
            borrow_text = min(borrow_dates) if borrow_dates else ''
            due_text = _fmt_date(due_date)

            if is_overdue:
                body = format_overdue_reminder_body(
                    borrower_name, borrow_text, products_text, due_text, overdue_days,
                )
                subject = f'实验室物料逾期提醒（已逾期{overdue_days}天）：{products_text}'
                mail_type = 'overdue_reminder'
            else:
                body = format_due_reminder_body(
                    borrower_name, borrow_text, products_text, due_text,
                )
                subject = f'实验室物料归还提醒：{products_text}'
                mail_type = 'due_reminder'
            if len(subject) > 180:
                subject = subject[:177] + '...'

            related = ','.join(str(r.id) for r in items)
            try:
                send_smtp_mail(
                    openid,
                    subject=subject,
                    message=body,
                    recipient_list=[staff.email.strip()],
                    fail_silently=False,
                    mail_type=mail_type,
                    recipient_name=borrower_name,
                    related_ids=related,
                )
            except Exception as e:
                self.stderr.write(self.style.ERROR(
                    f'发送失败 staff={staff_id} due={due_date}: {e}'
                ))
                continue

            for row in items:
                row.due_reminder_last_sent = today
                row.save(update_fields=['due_reminder_last_sent', 'update_time'])
            sent += 1

        self.stdout.write(self.style.SUCCESS(f'已发送 {sent} 封到期/逾期提醒邮件'))
