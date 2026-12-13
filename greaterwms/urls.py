from django.contrib import admin
from django.conf import settings
from django.urls import path, include, re_path
from django.views.generic.base import TemplateView
from django.views.decorators.csrf import ensure_csrf_cookie
from django.contrib.staticfiles.views import serve
from . import views


def return_static(request, path, insecure=True, **kwargs):
  return serve(request, path, insecure, **kwargs)


urlpatterns = [
    path('admin/', admin.site.urls),
    path('', ensure_csrf_cookie(TemplateView.as_view(template_name='dist/spa/index.html'))),
    path('staff/', include('staff.urls')),
    path('login/', include('userlogin.urls')),
    path('labborrow/', include('labborrow.urls')),
    re_path(r'^favicon\.ico$', views.favicon, name='favicon'),
    re_path('^css/.*$', views.css, name='css'),
    re_path('^js/.*$', views.js, name='js'),
    re_path('^statics/.*$', views.statics, name='statics'),
    re_path('^fonts/.*$', views.fonts, name='fonts'),
    re_path(r'^robots.txt', views.robots, name='robots'),
    re_path(r'^media/(?P<path>.*)$', views.media, name='media'),
    re_path(r'^static/(?P<path>.*)$', return_static, name='static')
]
