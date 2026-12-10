from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [('labborrow', '0008_resale')]
    operations = [
        migrations.AlterField('materialmodel', 'status', models.CharField(choices=[('in_stock', '在库'), ('pending_borrow', '审批中'), ('borrowed', '借用中'), ('maintenance', '维修中'), ('pending_resale', '转销审批中'), ('resold', '已转销')], default='in_stock', max_length=32, verbose_name='状态')),
        migrations.AlterField('borrowmodel', 'status', models.CharField(choices=[('pending_deposit', '待提交押金'), ('pending_approve', '待审批'), ('borrowed', '借用中'), ('pending_return', '待验收归还'), ('returned', '已归还'), ('rejected', '已驳回'), ('cancelled', '已取消'), ('converted_to_resale', '已转销')], default='pending_deposit', max_length=32, verbose_name='状态')),
    ]
