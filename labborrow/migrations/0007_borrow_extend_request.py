from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [('labborrow', '0006_profile_email_and_todo_attachment')]
    operations = [
        migrations.AddField('borrowmodel', 'extend_requested_days', models.IntegerField(default=0, verbose_name='申请延期天数')),
        migrations.AddField('borrowmodel', 'extend_request_status', models.CharField(blank=True, default='', max_length=16, verbose_name='延期申请状态')),
        migrations.AddField('borrowmodel', 'extend_request_remark', models.CharField(blank=True, default='', max_length=512, verbose_name='延期申请备注')),
        migrations.AddField('borrowmodel', 'due_reminder_last_sent', models.DateField(blank=True, null=True, verbose_name='最近应还提醒日期')),
    ]
