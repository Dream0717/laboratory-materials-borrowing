from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ('labborrow', '0016_damage_report'),
    ]

    operations = [
        migrations.AddField(
            model_name='materialmodel',
            name='material_no',
            field=models.CharField(blank=True, default='', max_length=255, verbose_name='物料号'),
        ),
        migrations.AddIndex(
            model_name='materialmodel',
            index=models.Index(fields=['openid', 'product_name'], name='lab_material_openid_pname_idx'),
        ),
    ]
