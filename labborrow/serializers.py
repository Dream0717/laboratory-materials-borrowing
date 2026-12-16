from rest_framework import serializers
from .models import MaterialModel, BorrowModel, ResaleModel, DamageModel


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

    def to_representation(self, instance):
        data = super().to_representation(instance)
        if data.get('deposit_screenshot'):
            from .private_files import private_file_url
            data['deposit_screenshot'] = private_file_url(instance.openid, data['deposit_screenshot'])
        try:
            from staff.models import ListModel
            staff = None
            staff_id = getattr(instance, 'borrower_staff_id', None)
            fallback = getattr(instance, 'borrower_name', '') or ''
            if staff_id:
                staff = ListModel.objects.filter(
                    id=staff_id, openid=instance.openid, is_delete=False
                ).first()
            if not staff and fallback:
                staff = ListModel.objects.filter(
                    openid=instance.openid, staff_name=fallback, is_delete=False
                ).first()
            if staff:
                data['borrower_name'] = (staff.real_name or staff.staff_name or fallback).strip()
        except Exception:
            pass
        return data


class ResaleSerializer(serializers.ModelSerializer):
    class Meta:
        model = ResaleModel
        exclude = ['is_delete']
        read_only_fields = ['id', 'create_time', 'update_time']


class DamageSerializer(serializers.ModelSerializer):
    create_time = serializers.DateTimeField(read_only=True, format='%Y-%m-%d %H:%M:%S')
    update_time = serializers.DateTimeField(read_only=True, format='%Y-%m-%d %H:%M:%S')

    class Meta:
        model = DamageModel
        exclude = ['is_delete']
        read_only_fields = ['id', 'create_time', 'update_time']
