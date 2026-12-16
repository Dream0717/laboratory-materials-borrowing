from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ('labborrow', '0015_borrow_refund_confirmed'),
    ]

    operations = [
        migrations.AlterField(
            model_name='materialmodel',
            name='status',
            field=models.CharField(
                choices=[
                    ('in_stock', '在库'),
                    ('pending_borrow', '审批中'),
                    ('borrowed', '借用中'),
                    ('maintenance', '维修中'),
                    ('pending_resale', '转销审批中'),
                    ('resold', '已转销'),
                    ('pending_damage', '报损审批中'),
                ],
                default='in_stock',
                max_length=32,
                verbose_name='状态',
            ),
        ),
        migrations.AlterField(
            model_name='borrowmodel',
            name='status',
            field=models.CharField(
                choices=[
                    ('pending_deposit', '待提交押金'),
                    ('pending_approve', '待审批'),
                    ('borrowed', '借用中'),
                    ('pending_return', '待验收归还'),
                    ('returned', '已归还'),
                    ('rejected', '已驳回'),
                    ('cancelled', '已取消'),
                    ('converted_to_resale', '已转销'),
                    ('converted_to_damage', '已报损'),
                ],
                default='pending_deposit',
                max_length=32,
                verbose_name='状态',
            ),
        ),
        migrations.CreateModel(
            name='DamageModel',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('material_id', models.IntegerField(verbose_name='物料ID')),
                ('borrow_id', models.IntegerField(default=0, verbose_name='借用单ID')),
                ('applicant_staff_id', models.IntegerField(default=0, verbose_name='申请人员工ID')),
                ('applicant_name', models.CharField(default='', max_length=255)),
                ('reason', models.CharField(blank=True, default='', max_length=512, verbose_name='报损原因')),
                ('status', models.CharField(
                    choices=[('pending', '待审批'), ('approved', '已通过'), ('rejected', '已驳回')],
                    default='pending',
                    max_length=16,
                )),
                ('review_remark', models.CharField(blank=True, default='', max_length=512)),
                ('openid', models.CharField(max_length=255)),
                ('is_delete', models.BooleanField(default=False)),
                ('create_time', models.DateTimeField(auto_now_add=True)),
                ('update_time', models.DateTimeField(auto_now=True)),
            ],
            options={
                'db_table': 'lab_damage',
                'ordering': ['-id'],
            },
        ),
        migrations.AddIndex(
            model_name='damagemodel',
            index=models.Index(fields=['openid', 'status'], name='lab_damage_openid_status_idx'),
        ),
    ]
