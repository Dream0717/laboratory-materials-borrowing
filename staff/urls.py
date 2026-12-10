from django.urls import path, re_path
from . import views
from . import apply_views

urlpatterns = [
    path(r'', views.APIViewSet.as_view({"get": "list", "post": "create"}), name="staff"),
    path(r'type/', views.TypeAPIViewSet.as_view({"get": "list"}), name="stafftype"),
    path(r'file/', views.FileDownloadView.as_view({"get": "list"}), name="stafffiledownload"),
    path(r'public/tenant/', apply_views.TenantPublicView.as_view(), name="staff_tenant"),
    path(r'me/', apply_views.MyRoleView.as_view(), name="staff_me"),
    path(r'me/update/', apply_views.ProfileUpdateView.as_view(), name="staff_me_update"),
    path(r'apply/', apply_views.RegisterApplyView.as_view(), name="staff_apply"),
    path(r'apply/list/', apply_views.RegisterApplyListView.as_view(), name="staff_apply_list"),
    re_path(r'^apply/(?P<pk>\d+)/action/$', apply_views.RegisterApplyActionView.as_view(), name="staff_apply_action"),
    re_path(r'^(?P<pk>\d+)/$', views.APIViewSet.as_view({
        'get': 'retrieve',
        'put': 'update',
        'patch': 'partial_update',
        'delete': 'destroy'
    }), name="staff_1")
]
