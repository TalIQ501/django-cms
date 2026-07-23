from rest_framework import serializers

from .models import (
    ComplaintCategory,
    ComplaintSubCategory,
    ComplaintType,
    Complaint,
    ComplaintActionLog,
    Comment
)


class ComplaintCategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = ComplaintCategory
        fields = [
            'id', 
            'name', 
            'active_user', 
            'added_by'
        ]
        read_only_fields = ['added_by']


class ComplaintSubCategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = ComplaintSubCategory
        fields = [
            'id', 
            'name', 
            'complaint_category', 
            'added_by'
        ]
        read_only_fields = ['added_by']


class ComplaintTypeSerializer(serializers.ModelSerializer):
    class Meta:
        model = ComplaintType
        fields = [
            'id', 
            'name', 
            'complaint_subcategory', 
            'added_by'
        ]
        read_only_fields = ['added_by']


class ComplaintListSerializer(serializers.ModelSerializer):
    submitted_by = serializers.CharField(source='submitted_by.username', read_only=True)
    complaint_type = serializers.CharField(source='complaint_type.name', read_only=True)

    class Meta:
        model = Complaint
        fields = [
            'id',
            'status',
            'submitted_by',
            'complaint_type',
            'office_allocation',
            'date_registered',
            'resolution_hours',
            'priority',
            'description'
        ]


class ComplaintCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Complaint
        exclude = [
            'submitted_by',
            'status'
        ]


class ComplaintActionLogSerializer(serializers.ModelSerializer):
    marked_by = serializers.CharField(source='marked_by.username', read_only=True)
    marked_to = serializers.CharField(source='marked_to.username', read_only=True)
    complaint_id = serializers.IntegerField(source='complaint.id', read_only=True)

    class Meta:
        model = ComplaintActionLog
        fields = [
            'id',
            'action',
            'remarks',
            'mark_level',
            'marked_by',
            'marked_to',
            'complaint_id',
            'trs_time'
        ]


class ActionCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = ComplaintActionLog
        fields = [
            'action',
            'remarks'
        ]


class CommentSerializer(serializers.ModelSerializer):
    made_by = serializers.CharField(source='made_by.username', read_only=True)

    class Meta:
        model = Comment
        fields = [
            'id',
            'text',
            'made_by',
            'trs_time'
        ]

class CommentCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Comment
        fields = ['text']
