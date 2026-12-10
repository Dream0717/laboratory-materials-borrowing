from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('labborrow', '0002_settings_deposit_apply'),
    ]

    operations = [
        migrations.AddField(
            model_name='borrowmodel',
            name='borrow_matter',
            field=models.CharField(blank=True, default='', max_length=255, verbose_name='借用事宜'),
        ),
        migrations.AddField(
            model_name='borrowmodel',
            name='use_org',
            field=models.CharField(blank=True, default='', max_length=255, verbose_name='使用单位'),
        ),
        migrations.AddField(
            model_name='borrowmodel',
            name='start_date',
            field=models.DateField(blank=True, null=True, verbose_name='使用开始日期'),
        ),
        migrations.AddField(
            model_name='borrowmodel',
            name='usage_purpose',
            field=models.CharField(blank=True, default='', max_length=512, verbose_name='用途'),
        ),
        migrations.AddField(
            model_name='borrowmodel',
            name='equipment_demand',
            field=models.CharField(blank=True, default='', max_length=512, verbose_name='设备需求'),
        ),
        migrations.AddField(
            model_name='borrowmodel',
            name='responsible_person',
            field=models.CharField(blank=True, default='', max_length=255, verbose_name='责任人'),
        ),
        migrations.AddField(
            model_name='borrowmodel',
            name='borrower_changed',
            field=models.BooleanField(default=False, verbose_name='借用人已改非本人'),
        ),
        migrations.AddField(
            model_name='borrowmodel',
            name='apply_group_id',
            field=models.CharField(blank=True, default='', max_length=64, verbose_name='批量申请组号'),
        ),
    ]
