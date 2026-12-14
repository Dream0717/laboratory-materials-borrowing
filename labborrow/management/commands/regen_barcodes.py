from django.core.management.base import BaseCommand
from django.db import transaction

from labborrow.models import BorrowModel, MaterialModel
from labborrow.views import build_barcode


class Command(BaseCommand):
    help = '按新规则重算物料条码（名称+序列号，仅字母数字），并同步借用单条码'

    def add_arguments(self, parser):
        parser.add_argument(
            '--dry-run',
            action='store_true',
            help='只预览，不写库',
        )

    def handle(self, *args, **options):
        dry_run = bool(options.get('dry_run'))
        materials = list(MaterialModel.objects.filter(is_delete=False).order_by('id'))
        changed = 0
        collisions = []
        seen = {}

        for m in materials:
            new_code = build_barcode(m.product_type, m.product_name, m.serial_no)
            if not new_code:
                collisions.append((m.id, m.barcode, '(empty)'))
                continue
            key = (m.openid, new_code)
            if key in seen and seen[key] != m.id:
                collisions.append((m.id, m.barcode, new_code))
                continue
            seen[key] = m.id
            if m.barcode == new_code:
                continue
            changed += 1
            self.stdout.write(f'#{m.id}: {m.barcode} -> {new_code}')
            if dry_run:
                continue
            with transaction.atomic():
                old = m.barcode
                m.barcode = new_code
                m.save(update_fields=['barcode', 'update_time'])
                BorrowModel.objects.filter(
                    openid=m.openid, material_id=m.id, is_delete=False
                ).exclude(barcode=new_code).update(barcode=new_code)
                # 兼容：若借用单按旧条码关联，再补一次
                BorrowModel.objects.filter(
                    openid=m.openid, barcode=old, is_delete=False
                ).update(barcode=new_code)

        if collisions:
            self.stderr.write(self.style.ERROR(f'冲突/空条码 {len(collisions)} 条：'))
            for mid, old, new in collisions[:50]:
                self.stderr.write(f'  material#{mid}: {old} -> {new}')

        msg = f'{"预览" if dry_run else "已更新"} {changed} 条物料条码'
        if collisions:
            msg += f'，跳过冲突 {len(collisions)} 条'
        self.stdout.write(self.style.SUCCESS(msg))
