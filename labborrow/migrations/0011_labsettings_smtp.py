from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('labborrow', '0010_resale_customer_source'),
    ]

    operations = [
        migrations.AddField(
            model_name='labsettingsmodel',
            name='email_host',
            field=models.CharField(blank=True, default='', max_length=255, verbose_name='SMTP主机'),
        ),
        migrations.AddField(
            model_name='labsettingsmodel',
            name='email_port',
            field=models.IntegerField(default=465, verbose_name='SMTP端口'),
        ),
        migrations.AddField(
            model_name='labsettingsmodel',
            name='email_use_ssl',
            field=models.BooleanField(default=True, verbose_name='SMTP使用SSL'),
        ),
        migrations.AddField(
            model_name='labsettingsmodel',
            name='email_host_user',
            field=models.CharField(blank=True, default='', max_length=255, verbose_name='SMTP发件账号'),
        ),
        migrations.AddField(
            model_name='labsettingsmodel',
            name='email_host_password',
            field=models.CharField(blank=True, default='', max_length=255, verbose_name='SMTP授权码'),
        ),
        migrations.AddField(
            model_name='labsettingsmodel',
            name='email_from',
            field=models.CharField(blank=True, default='', max_length=255, verbose_name='发件人显示地址'),
        ),
    ]
