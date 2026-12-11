from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('labborrow', '0011_labsettings_smtp'),
    ]

    operations = [
        migrations.CreateModel(
            name='EmailSentLogModel',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('openid', models.CharField(max_length=255, verbose_name='Openid')),
                ('mail_type', models.CharField(choices=[('due_reminder', '到期提醒'), ('test', '测试邮件'), ('other', '其他')], default='other', max_length=32, verbose_name='邮件类型')),
                ('subject', models.CharField(default='', max_length=512, verbose_name='主题')),
                ('body', models.TextField(blank=True, default='', verbose_name='正文')),
                ('recipients', models.CharField(default='', max_length=1024, verbose_name='收件人')),
                ('recipient_name', models.CharField(blank=True, default='', max_length=255, verbose_name='收件人姓名')),
                ('from_email', models.CharField(blank=True, default='', max_length=255, verbose_name='发件人')),
                ('status', models.CharField(choices=[('sent', '已发送'), ('failed', '发送失败')], default='sent', max_length=16, verbose_name='状态')),
                ('error_message', models.CharField(blank=True, default='', max_length=1024, verbose_name='失败原因')),
                ('related_ids', models.CharField(blank=True, default='', max_length=512, verbose_name='关联借用单ID')),
                ('create_time', models.DateTimeField(auto_now_add=True, verbose_name='发送时间')),
            ],
            options={
                'verbose_name': 'Email Sent Log',
                'db_table': 'lab_email_sent_log',
                'ordering': ['-id'],
            },
        ),
        migrations.AddIndex(
            model_name='emailsentlogmodel',
            index=models.Index(fields=['openid', 'create_time'], name='lab_email_s_openid_7a1c0d_idx'),
        ),
        migrations.AddIndex(
            model_name='emailsentlogmodel',
            index=models.Index(fields=['openid', 'mail_type'], name='lab_email_s_openid_3f8e2a_idx'),
        ),
    ]
