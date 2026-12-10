from django.apps import AppConfig


class LabborrowConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'labborrow'

    def ready(self):
        # 启动云日志上传后台线程（失败不影响启动）
        try:
            from .cloud_logs import start_cloud_log_uploader
            start_cloud_log_uploader()
        except Exception:
            pass
