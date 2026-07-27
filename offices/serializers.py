
from rest_framework import serializers
from .models import (
    Office, 
    OfficeAllocation
)


class OfficeListSerializer(serializers.ModelSerializer):
    added_by = serializers.CharField(source='added_by.username', read_only=True)
    current_company = serializers.CharField(read_only=True)
    current_company_displayname = serializers.CharField(read_only=True)
    office_displayname = serializers.StringRelatedField(source='office', read_only=True)

    class Meta:
        model = Office
        fields = '__all__'
        read_only_fields = ['added_by']


class OfficeAllocationListSerializer(serializers.ModelSerializer):
    company_displayname = serializers.StringRelatedField(source='company', read_only=True)
    office_displayname = serializers.StringRelatedField(source='office', read_only=True)
    added_by = serializers.CharField(source='added_by.username', read_only=True)

    class Meta:
        model = OfficeAllocation
        fields = '__all__'