from django.db import migrations, models


def encrypt_existing_smtp_passwords(apps, schema_editor):
    LabSettingsModel = apps.get_model('labborrow', 'LabSettingsModel')
    from labborrow.mail_util import encrypt_smtp_password

    for config in LabSettingsModel.objects.exclude(email_host_password='').iterator():
        encrypted = encrypt_smtp_password(config.email_host_password)
        if encrypted != config.email_host_password:
            config.email_host_password = encrypted
            config.save(update_fields=['email_host_password'])


class Migration(migrations.Migration):
    dependencies = [
        ('labborrow', '0013_email_overdue_mail_type'),
    ]

    operations = [
        migrations.AlterField(
            model_name='labsettingsmodel',
            name='email_host_password',
            field=models.CharField(
                blank=True,
                default='',
                max_length=1024,
                verbose_name='SMTP授权码（加密）',
            ),
        ),
        migrations.RunPython(encrypt_existing_smtp_passwords, migrations.RunPython.noop),
    ]
