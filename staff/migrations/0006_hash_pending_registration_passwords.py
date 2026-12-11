from django.contrib.auth.hashers import identify_hasher, make_password
from django.db import migrations


def hash_pending_passwords(apps, schema_editor):
    RegisterApplyModel = apps.get_model('staff', 'RegisterApplyModel')
    for application in RegisterApplyModel.objects.exclude(password='').iterator():
        try:
            identify_hasher(application.password)
        except ValueError:
            application.password = make_password(application.password)
            application.save(update_fields=['password'])


class Migration(migrations.Migration):
    dependencies = [
        ('staff', '0005_rename_apply'),
    ]

    operations = [
        migrations.RunPython(hash_pending_passwords, migrations.RunPython.noop),
    ]
