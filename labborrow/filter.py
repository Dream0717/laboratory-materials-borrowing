from django_filters import CharFilter, FilterSet
from .models import MaterialModel, BorrowModel


class MaterialFilter(FilterSet):
    class Meta:
        model = MaterialModel
        fields = {
            'id': ['exact', 'gte', 'lte'],
            'product_type': ['exact', 'icontains'],
            'product_name': ['exact', 'icontains'],
            'serial_no': ['exact', 'icontains'],
            'barcode': ['exact', 'icontains'],
            'status': ['exact'],
            'batch_no': ['exact', 'icontains'],
            'create_time': ['exact', 'gte', 'lte'],
        }


class BorrowFilter(FilterSet):
    # extend_pending 是前端虚拟状态，真实过滤在 ViewSet.get_queryset
    status = CharFilter(method='filter_status')

    class Meta:
        model = BorrowModel
        fields = {
            'id': ['exact', 'gte', 'lte'],
            'barcode': ['exact', 'icontains'],
            'borrower_name': ['exact', 'icontains'],
            'due_date': ['exact', 'gte', 'lte'],
            'create_time': ['exact', 'gte', 'lte'],
        }

    def filter_status(self, queryset, name, value):
        if not value or value == 'extend_pending':
            return queryset
        return queryset.filter(status=value)
