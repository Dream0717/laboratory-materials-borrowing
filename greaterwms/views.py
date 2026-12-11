from django.http import StreamingHttpResponse
from django.conf import settings
from django.core.exceptions import SuspiciousFileOperation
from django.http import Http404
from wsgiref.util import FileWrapper
import mimetypes, os
from django.views.static import serve as static_serve


def _serve_spa_asset(request, asset_path):
    """Serve SPA assets through Django's path-safe static file handler."""
    root = os.path.join(settings.BASE_DIR, 'templates', 'dist', 'spa')
    try:
        return static_serve(request, asset_path, document_root=root)
    except SuspiciousFileOperation as exc:
        raise Http404 from exc


def media(request, path):
    normalized = path.replace('\\', '/').split('/')
    private = (
        (len(normalized) >= 2 and normalized[1] in ('resale', 'lab_deposit'))
        or normalized[0] == 'todo_attachments'
    )
    if private:
        raise Http404
    return static_serve(request, path, document_root=settings.MEDIA_ROOT)


def robots(request):
    return _serve_spa_asset(request, 'robots.txt')

def favicon(request):
    path = str(settings.BASE_DIR) + '/static/img/logo.png'
    content_type, encoding = mimetypes.guess_type(path)
    resp = StreamingHttpResponse(FileWrapper(open(path, 'rb')), content_type=content_type)
    resp['Cache-Control'] = "max-age=864000000000"
    return resp

def css(request):
    return _serve_spa_asset(request, request.path_info.lstrip('/'))

def js(request):
    return _serve_spa_asset(request, request.path_info.lstrip('/'))

def statics(request):
    return _serve_spa_asset(request, request.path_info.lstrip('/'))

def fonts(request):
    return _serve_spa_asset(request, request.path_info.lstrip('/'))
