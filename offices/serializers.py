from rest_framework import serializers
from .models import (
    Office, 
    OfficeType, 
    Building, 
    OfficeAllocation
)


class OfficeSerializer(serializers.ModelSerializer):
    added_by = serializers.CharField(source='added_by.username', read_only=True)
    office_type_displayname = serializers.CharField(source='office_type.name')
    building_displayname = serializers.CharField(source='building.name')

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
    company_displayname = serializers.StringRelatedField(source='company', read_only=True)
    office_displayname = serializers.StringRelatedField(source='office', read_only=True)
    added_by = serializers.CharField(source='added_by.username')

    class Meta:
        model = OfficeAllocation
        fields = '__all__'
        read_only_fields = ['added_by']