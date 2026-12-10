from django_filters import FilterSet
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
    class Meta:
        model = BorrowModel
        fields = {
            'id': ['exact', 'gte', 'lte'],
            'barcode': ['exact', 'icontains'],
            'borrower_name': ['exact', 'icontains'],
            'status': ['exact'],
            'due_date': ['exact', 'gte', 'lte'],
            'create_time': ['exact', 'gte', 'lte'],
        }
