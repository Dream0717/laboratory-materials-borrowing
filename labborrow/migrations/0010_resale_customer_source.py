from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('labborrow', '0009_alter_borrowmodel_status_alter_materialmodel_status'),
    ]

    operations = [
        migrations.AddField(
            model_name='resalemodel',
            name='customer_name',
            field=models.CharField(blank=True, default='', max_length=255, verbose_name='客户名称'),
        ),
        migrations.AddField(
            model_name='resalemodel',
            name='source',
            field=models.CharField(blank=True, default='stock', max_length=16, verbose_name='来源'),
        ),
    ]
