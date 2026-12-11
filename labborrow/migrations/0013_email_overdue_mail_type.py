from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('labborrow', '0012_email_sent_log'),
    ]

    operations = [
        migrations.AlterField(
            model_name='emailsentlogmodel',
            name='mail_type',
            field=models.CharField(
                choices=[
                    ('due_reminder', '到期提醒'),
                    ('overdue_reminder', '逾期提醒'),
                    ('test', '测试邮件'),
                    ('other', '其他'),
                ],
                default='other',
                max_length=32,
                verbose_name='邮件类型',
            ),
        ),
    ]
