from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [('labborrow', '0007_borrow_extend_request')]
    operations = [
        migrations.CreateModel(
            name='ResaleModel',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('material_id', models.IntegerField(verbose_name='物料ID')),
                ('borrow_id', models.IntegerField(default=0, verbose_name='借用单ID')),
                ('applicant_staff_id', models.IntegerField(default=0, verbose_name='申请人员工ID')),
                ('applicant_name', models.CharField(default='', max_length=255)),
                ('reason', models.CharField(blank=True, default='', max_length=512)),
                ('attachments', models.JSONField(blank=True, default=list)),
                ('status', models.CharField(choices=[('pending', '待审批'), ('approved', '已通过'), ('rejected', '已驳回')], default='pending', max_length=16)),
                ('review_remark', models.CharField(blank=True, default='', max_length=512)),
                ('openid', models.CharField(max_length=255)),
                ('is_delete', models.BooleanField(default=False)),
                ('create_time', models.DateTimeField(auto_now_add=True)),
                ('update_time', models.DateTimeField(auto_now=True)),
            ],
            options={'db_table': 'lab_resale', 'ordering': ['-id']},
        ),
    ]
