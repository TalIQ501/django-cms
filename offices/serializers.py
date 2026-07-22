from rest_framework import serializers
from .models import (
    Office, 
    OfficeType, 
    Building, 
    OfficeAllocation
)


class OfficeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Office
        fields = '__all__'
        read_only_fields = ['added_by']


class OfficeTypeSerializer(serializers.ModelSerializer):
    class Meta:
        model = OfficeType
        fields = '__all__'
        read_only_fields = ['added_by']


class BuildingSerializer(serializers.ModelSerializer):
    class Meta:
        model = Building
        fields = '__all__'
        read_only_fields = ['added_by']


class OfficeAllocationSerializer(serializers.ModelSerializer):
    class Meta:
        model = OfficeAllocation
        fields = '__all__'
        read_only_fields = ['added_by']