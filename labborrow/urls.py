from django.urls import path, re_path
from . import views

urlpatterns = [
    path('material/', views.MaterialViewSet.as_view({
        'get': 'list',
        'post': 'create',
    }), name='lab_material'),
    path('material/batch_inbound/', views.MaterialViewSet.as_view({
        'post': 'batch_inbound',
    }), name='lab_material_batch'),
    path('material/export_serials/', views.MaterialSerialExportView.as_view(), name='lab_material_export_serials'),
    path('material/by_barcode/', views.MaterialViewSet.as_view({
        'get': 'by_barcode',
    }), name='lab_material_barcode'),
    path('material/product_overview/', views.MaterialViewSet.as_view({
        'get': 'product_overview',
    }), name='lab_material_product_overview'),
    path('material/options/', views.MaterialViewSet.as_view({
        'get': 'field_options',
    }), name='lab_material_options'),
    path('material/update_group_valuation/', views.MaterialViewSet.as_view({
        'post': 'update_group_valuation',
    }), name='lab_material_group_valuation'),
    re_path(r'^material/(?P<pk>\d+)/$', views.MaterialViewSet.as_view({
        'get': 'retrieve',
        'put': 'update',
        'patch': 'partial_update',
        'delete': 'destroy',
    }), name='lab_material_detail'),

    path('borrow/', views.BorrowViewSet.as_view({
        'get': 'list',
        'post': 'create',
    }), name='lab_borrow'),
    re_path(r'^borrow/(?P<pk>\d+)/$', views.BorrowViewSet.as_view({
        'get': 'retrieve',
    }), name='lab_borrow_detail'),
    re_path(r'^borrow/(?P<pk>\d+)/submit_deposit/$', views.BorrowViewSet.as_view({
        'post': 'submit_deposit',
    }), name='lab_borrow_deposit'),
    re_path(r'^borrow/(?P<pk>\d+)/approve/$', views.BorrowViewSet.as_view({
        'post': 'approve',
    }), name='lab_borrow_approve'),
    re_path(r'^borrow/(?P<pk>\d+)/request_return/$', views.BorrowViewSet.as_view({
        'post': 'request_return',
    }), name='lab_borrow_request_return'),
    re_path(r'^borrow/(?P<pk>\d+)/confirm_return/$', views.BorrowViewSet.as_view({
        'post': 'confirm_return',
    }), name='lab_borrow_confirm_return'),
    re_path(r'^borrow/(?P<pk>\d+)/confirm_refund_received/$', views.BorrowViewSet.as_view({
        'post': 'confirm_refund_received',
    }), name='lab_borrow_confirm_refund_received'),
    re_path(r'^borrow/(?P<pk>\d+)/extend/$', views.BorrowViewSet.as_view({
        'post': 'extend_due',
    }), name='lab_borrow_extend'),
    re_path(r'^borrow/(?P<pk>\d+)/extend/action/$', views.BorrowViewSet.as_view({
        'post': 'extend_action',
    }), name='lab_borrow_extend_action'),
    path('payment-code/', views.PaymentCodeView.as_view(), name='lab_payment_code'),
    path('private-file/', views.PrivateMediaView.as_view(), name='lab_private_file'),
    path('resale/', views.ResaleView.as_view(), name='lab_resale'),
    re_path(r'^resale/(?P<pk>\d+)/action/$', views.ResaleActionView.as_view(), name='lab_resale_action'),
    path('damage/', views.DamageView.as_view(), name='lab_damage'),
    re_path(r'^damage/(?P<pk>\d+)/action/$', views.DamageActionView.as_view(), name='lab_damage_action'),
    re_path(r'^borrow/(?P<pk>\d+)/cancel/$', views.BorrowViewSet.as_view({
        'post': 'cancel',
    }), name='lab_borrow_cancel'),

    path('deposit/upload/', views.DepositUploadView.as_view(), name='lab_deposit_upload'),
    path('deposit/apply/', views.DepositApplyView.as_view(), name='lab_deposit_apply'),
    re_path(r'^deposit/apply/(?P<pk>\d+)/action/$', views.DepositApplyActionView.as_view(), name='lab_deposit_apply_action'),
    path('settings/', views.LabSettingsView.as_view(), name='lab_settings'),
    path('profile/', views.ProfileView.as_view(), name='lab_profile'),
    path('notify_counts/', views.NotifyCountsView.as_view(), name='lab_notify_counts'),
    path('email_settings/', views.EmailSettingsView.as_view(), name='lab_email_settings'),
    path('email_sent_logs/', views.EmailSentLogView.as_view(), name='lab_email_sent_logs'),
    path('oplog/', views.OperationLogView.as_view(), name='lab_oplog'),
    path('oplog/cloud_upload/', views.CloudLogUploadView.as_view(), name='lab_oplog_cloud_upload'),
    path('suggestion/', views.SuggestionView.as_view(), name='lab_suggestion'),
    path('product-demands/', views.ProductDemandView.as_view(), name='lab_product_demands'),
    re_path(r'^product-demands/(?P<pk>\d+)/review/$', views.ProductDemandReviewView.as_view(), name='lab_product_demand_review'),
    path('todo/', views.TodoView.as_view(), name='lab_todo'),
    re_path(r'^todo/(?P<pk>\d+)/complete/$', views.TodoCompleteView.as_view(), name='lab_todo_complete'),
]
