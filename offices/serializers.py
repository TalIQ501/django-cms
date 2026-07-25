
from rest_framework import serializers
from .models import (
    Office, 
    OfficeType, 
    Building, 
    OfficeAllocation
)


class OfficeListSerializer(serializers.ModelSerializer):
    added_by = serializers.CharField(source='added_by.username', read_only=True)
    office_type_displayname = serializers.CharField(source='office_type.name', read_only=True)
    building_displayname = serializers.CharField(source='building.name', read_only=True)
    current_company = serializers.CharField(read_only=True)
    current_company_displayname = serializers.CharField(read_only=True)

    class Meta:
        model = Office
        fields = '__all__'
        read_only_fields = ['added_by']


class OfficeTypeListSerializer(serializers.ModelSerializer):
    class Meta:
        model = OfficeType
        fields = '__all__'
        read_only_fields = ['added_by']


class BuildingListSerializer(serializers.ModelSerializer):
    class Meta:
        model = Building
        fields = '__all__'
        read_only_fields = ['added_by']


class OfficeAllocationListSerializer(serializers.ModelSerializer):
    company_displayname = serializers.StringRelatedField(source='company', read_only=True)
    office_displayname = serializers.StringRelatedField(source='office', read_only=True)
    added_by = serializers.CharField(source='added_by.username')

    class Meta:
        model = OfficeAllocation
        fields = '__all__'
        read_only_fields = ['added_by']