"""将操作日志定期上传到 GitHub 仓库 cloud-logs/ 目录。"""
import base64
import json
import os
import threading
import time
from datetime import datetime

from django.conf import settings
from django.utils import timezone


_uploader_started = False
_lock = threading.Lock()


def get_github_config():
    token = (
        os.environ.get('CLOUD_LOG_GITHUB_TOKEN')
        or os.environ.get('GITHUB_TOKEN')
        or getattr(settings, 'CLOUD_LOG_GITHUB_TOKEN', '')
        or ''
    ).strip()
    repo = (
        os.environ.get('CLOUD_LOG_GITHUB_REPO')
        or getattr(settings, 'CLOUD_LOG_GITHUB_REPO', '')
        or 'Dream0717/laboratory-materials-borrowing'
    ).strip()
    branch = (
        os.environ.get('CLOUD_LOG_GITHUB_BRANCH')
        or getattr(settings, 'CLOUD_LOG_GITHUB_BRANCH', '')
        or 'main'
    ).strip()
    return token, repo, branch


def get_interval_minutes(openid=''):
    from .models import LabSettingsModel
    qs = LabSettingsModel.objects.all()
    if openid:
        qs = qs.filter(openid=openid)
    obj = qs.order_by('-id').first()
    if not obj:
        return 60, True
    minutes = int(obj.cloud_log_interval_minutes or 60)
    if minutes < 5:
        minutes = 5
    if minutes > 24 * 60:
        minutes = 24 * 60
    return minutes, bool(obj.cloud_log_enabled)


def upload_pending_logs():
    """上传未同步日志到 GitHub cloud-logs/。"""
    from .models import OperationLogModel, LabSettingsModel
    token, repo, branch = get_github_config()
    if not token:
        return {'ok': False, 'detail': '未配置 CLOUD_LOG_GITHUB_TOKEN / GITHUB_TOKEN'}

    pending = list(OperationLogModel.objects.filter(synced=False).order_by('id')[:500])
    if not pending:
        return {'ok': True, 'detail': '无待上传日志', 'count': 0}

    lines = []
    ids = []
    for row in pending:
        ids.append(row.id)
        lines.append(json.dumps({
            'id': row.id,
            'openid': row.openid,
            'actor_staff_id': row.actor_staff_id,
            'actor_name': row.actor_name,
            'actor_role': row.actor_role,
            'module': row.module,
            'action': row.action,
            'method': row.method,
            'path': row.path,
            'detail': row.detail,
            'ip': row.ip,
            'status_code': row.status_code,
            'create_time': row.create_time.strftime('%Y-%m-%d %H:%M:%S') if row.create_time else '',
        }, ensure_ascii=False))
    content = '\n'.join(lines) + '\n'
    stamp = datetime.utcnow().strftime('%Y%m%d_%H%M%S')
    path = f'cloud-logs/{stamp}_ops.jsonl'

    import urllib.request
    api = f'https://api.github.com/repos/{repo}/contents/{path}'
    body = json.dumps({
        'message': f'chore(cloud-logs): upload {len(ids)} operation logs',
        'content': base64.b64encode(content.encode('utf-8')).decode('ascii'),
        'branch': branch,
    }).encode('utf-8')
    req = urllib.request.Request(
        api,
        data=body,
        method='PUT',
        headers={
            'Authorization': f'Bearer {token}',
            'Accept': 'application/vnd.github+json',
            'Content-Type': 'application/json',
            'User-Agent': 'lab-borrow-cloud-logs',
            'X-GitHub-Api-Version': '2022-11-28',
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            raw = resp.read().decode('utf-8')
            data = json.loads(raw) if raw else {}
    except Exception as exc:
        detail = str(exc)
        try:
            # urllib HTTPError 带响应体，便于定位 token/权限问题
            import urllib.error
            if isinstance(exc, urllib.error.HTTPError):
                body = exc.read().decode('utf-8', errors='ignore')
                detail = f'HTTP {exc.code}: {body[:500] or exc.reason}'
        except Exception:
            pass
        return {'ok': False, 'detail': detail, 'count': 0}

    OperationLogModel.objects.filter(id__in=ids).update(synced=True)
    now = timezone.now()
    LabSettingsModel.objects.all().update(cloud_log_last_upload=now)
    return {
        'ok': True,
        'detail': 'uploaded',
        'count': len(ids),
        'path': path,
        'html_url': (data.get('content') or {}).get('html_url', ''),
    }


def _loop():
    while True:
        try:
            minutes, enabled = get_interval_minutes()
            if enabled:
                upload_pending_logs()
            time.sleep(max(60, minutes * 60))
        except Exception:
            time.sleep(120)


def start_cloud_log_uploader():
    global _uploader_started
    with _lock:
        if _uploader_started:
            return
        # 避免 migrate / 管理命令重复起线程时污染
        if os.environ.get('RUN_MAIN') == 'false':
            return
        _uploader_started = True
        t = threading.Thread(target=_loop, name='cloud-log-uploader', daemon=True)
        t.start()
