from rest_framework import serializers
from .models import MaterialModel, BorrowModel, ResaleModel


class MaterialSerializer(serializers.ModelSerializer):
    create_time = serializers.DateTimeField(read_only=True, format='%Y-%m-%d %H:%M:%S')
    update_time = serializers.DateTimeField(read_only=True, format='%Y-%m-%d %H:%M:%S')

    class Meta:
        model = MaterialModel
        exclude = ['is_delete']
        read_only_fields = ['id', 'create_time', 'update_time']


class BorrowSerializer(serializers.ModelSerializer):
    create_time = serializers.DateTimeField(read_only=True, format='%Y-%m-%d %H:%M:%S')
    update_time = serializers.DateTimeField(read_only=True, format='%Y-%m-%d %H:%M:%S')
    due_date = serializers.DateField(format='%Y-%m-%d')
    start_date = serializers.DateField(format='%Y-%m-%d', required=False, allow_null=True)

    class Meta:
        model = BorrowModel
        exclude = ['is_delete']
        read_only_fields = ['id', 'create_time', 'update_time']


class ResaleSerializer(serializers.ModelSerializer):
    class Meta:
        model = ResaleModel
        exclude = ['is_delete']
        read_only_fields = ['id', 'create_time', 'update_time']
