from datetime import timedelta

from django.core.management.base import BaseCommand
from django.core.mail import send_mail
from django.conf import settings
from django.utils import timezone

from labborrow.models import BorrowModel
from staff.models import ListModel


class Command(BaseCommand):
    help = '向距离应还日期不超过3天的借用人发送每日提醒邮件'

    def handle(self, *args, **options):
        today = timezone.now().date()
        end = today + timedelta(days=3)
        rows = BorrowModel.objects.filter(
            status='borrowed', is_delete=False, due_date__gte=today, due_date__lte=end,
        ).exclude(due_reminder_last_sent=today)
        sent = 0
        for row in rows:
            staff = ListModel.objects.filter(id=row.borrower_staff_id, openid=row.openid, is_delete=False).first()
            if not staff or not staff.email:
                continue
            send_mail(
                subject=f'实验室物料归还提醒：{row.product_name}',
                message=(f'{row.borrower_name}，您借用的物料 {row.product_name}（序列号：{row.serial_no}）'
                         f'将在 {row.due_date} 到期，请及时归还或提交延期申请。'),
                from_email=getattr(settings, 'DEFAULT_FROM_EMAIL', None),
                recipient_list=[staff.email],
                fail_silently=False,
            )
            row.due_reminder_last_sent = today
            row.save(update_fields=['due_reminder_last_sent', 'update_time'])
            sent += 1
        self.stdout.write(self.style.SUCCESS(f'已发送 {sent} 封到期提醒邮件'))
