from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('labborrow', '0003_borrow_apply_fields'),
    ]

    operations = [
        migrations.AddField(
            model_name='labsettingsmodel',
            name='cloud_log_interval_minutes',
            field=models.IntegerField(default=60, verbose_name='云日志上传间隔(分钟)'),
        ),
        migrations.AddField(
            model_name='labsettingsmodel',
            name='cloud_log_enabled',
            field=models.BooleanField(default=True, verbose_name='启用云日志上传'),
        ),
        migrations.AddField(
            model_name='labsettingsmodel',
            name='cloud_log_last_upload',
            field=models.DateTimeField(blank=True, null=True, verbose_name='上次云日志上传时间'),
        ),
        migrations.CreateModel(
            name='OperationLogModel',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('openid', models.CharField(max_length=255, verbose_name='Openid')),
                ('actor_staff_id', models.IntegerField(default=0, verbose_name='操作人ID')),
                ('actor_name', models.CharField(default='', max_length=255, verbose_name='操作人')),
                ('actor_role', models.CharField(default='', max_length=64, verbose_name='操作人角色')),
                ('module', models.CharField(default='', max_length=64, verbose_name='模块')),
                ('action', models.CharField(default='', max_length=128, verbose_name='动作')),
                ('method', models.CharField(default='', max_length=16, verbose_name='HTTP方法')),
                ('path', models.CharField(default='', max_length=512, verbose_name='请求路径')),
                ('detail', models.TextField(blank=True, default='', verbose_name='详情')),
                ('ip', models.CharField(blank=True, default='', max_length=64, verbose_name='IP')),
                ('status_code', models.IntegerField(default=0, verbose_name='响应码')),
                ('synced', models.BooleanField(default=False, verbose_name='已上传云日志')),
                ('create_time', models.DateTimeField(auto_now_add=True, verbose_name='创建时间')),
            ],
            options={
                'verbose_name': 'Operation Log',
                'db_table': 'lab_operation_log',
                'ordering': ['-id'],
            },
        ),
        migrations.AddIndex(
            model_name='operationlogmodel',
            index=models.Index(fields=['openid', 'create_time'], name='lab_operati_openid_7d2f1a_idx'),
        ),
        migrations.AddIndex(
            model_name='operationlogmodel',
            index=models.Index(fields=['openid', 'actor_role'], name='lab_operati_openid_role_idx'),
        ),
        migrations.AddIndex(
            model_name='operationlogmodel',
            index=models.Index(fields=['synced'], name='lab_operati_synced_idx'),
        ),
    ]
