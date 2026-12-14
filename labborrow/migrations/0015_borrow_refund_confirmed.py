from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('labborrow', '0014_encrypt_smtp_passwords'),
    ]

    operations = [
        migrations.AddField(
            model_name='borrowmodel',
            name='refund_confirmed',
            field=models.BooleanField(default=False, verbose_name='借用人已确认押金到账'),
        ),
    ]
