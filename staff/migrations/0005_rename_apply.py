from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('staff', '0004_profile_email_and_todo_attachment'),
    ]

    operations = [
        migrations.CreateModel(
            name='RenameApplyModel',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('staff_id', models.IntegerField(verbose_name='员工ID')),
                ('old_name', models.CharField(max_length=255, verbose_name='原用户名')),
                ('new_name', models.CharField(max_length=255, verbose_name='新用户名')),
                ('applicant_name', models.CharField(blank=True, default='', max_length=255)),
                ('openid', models.CharField(max_length=255)),
                ('status', models.CharField(default='pending', max_length=16)),
                ('remark', models.CharField(blank=True, default='', max_length=512)),
                ('approve_by', models.CharField(blank=True, default='', max_length=255)),
                ('is_delete', models.BooleanField(default=False)),
                ('create_time', models.DateTimeField(auto_now_add=True)),
                ('update_time', models.DateTimeField(auto_now=True, null=True)),
            ],
            options={
                'db_table': 'staff_rename_apply',
                'ordering': ['-id'],
            },
        ),
    ]
