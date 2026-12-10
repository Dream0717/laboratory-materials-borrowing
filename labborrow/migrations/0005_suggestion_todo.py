from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('labborrow', '0004_operation_log_cloud'),
    ]

    operations = [
        migrations.CreateModel(
            name='SuggestionTodoModel',
            fields=[
                ('id', models.AutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('openid', models.CharField(max_length=255, verbose_name='Openid')),
                ('content', models.TextField(verbose_name='建议内容')),
                ('submitter_name', models.CharField(default='', max_length=255, verbose_name='提交人')),
                ('submitter_staff_id', models.IntegerField(default=0, verbose_name='提交人员工ID')),
                ('status', models.CharField(choices=[('pending', '待办'), ('done', '已办理')], default='pending', max_length=16, verbose_name='状态')),
                ('handled_by', models.CharField(blank=True, default='', max_length=255, verbose_name='办理人')),
                ('handled_time', models.DateTimeField(blank=True, null=True, verbose_name='办理时间')),
                ('handle_remark', models.CharField(blank=True, default='', max_length=512, verbose_name='办理备注')),
                ('is_delete', models.BooleanField(default=False, verbose_name='删除标记')),
                ('create_time', models.DateTimeField(auto_now_add=True, verbose_name='创建时间')),
                ('update_time', models.DateTimeField(auto_now=True, blank=True, null=True, verbose_name='更新时间')),
            ],
            options={
                'verbose_name': 'Suggestion Todo',
                'db_table': 'lab_suggestion_todo',
                'ordering': ['-id'],
            },
        ),
        migrations.AddIndex(
            model_name='suggestiontodomodel',
            index=models.Index(fields=['openid', 'status'], name='lab_suggest_openid_7c0f6c_idx'),
        ),
        migrations.AddIndex(
            model_name='suggestiontodomodel',
            index=models.Index(fields=['openid', 'create_time'], name='lab_suggest_openid_a1b2c3_idx'),
        ),
    ]
