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
            'added_by',
            'trs_time'
        ]

class ComplaintSubCategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = ComplaintSubCategory
        fields = [
            'id',
            'name',
            'complaint_category',
            'added_by',
            'trs_time'
        ]

class ComplaintTypeSerializer(serializers.ModelSerializer):
    class Meta:
        model = ComplaintType
        fields = [
            'name',
            'complaint_subcategory',
            'time_to_complete',
            'added_by',
            'trs_time'
        ]

class ComplaintSerializer(serializers.ModelSerializer):
    class Meta:
        model = Complaint
        fields = [
            'id',
            'submitted_by',
            'date_registered',
            'status',
            'priority',
            'ext_no',
            'contact_no',
            'resolution_hours',
            'complaint_type',
            'office_allocation',
            'trs_time'
        ]

class ComplaintActionLogSerializer(serializers.ModelSerializer):
    class Meta:
        model = ComplaintActionLog
        fields = [
            'marked_by',
            'marked_to',
            'order_by',
            'mark_level',
            'remarks',
            'complaint',
            'action',
            'trs_time'
        ]

class CommentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Comment
        fields = [
            'comment',
            'complaint',
            'made_by',
            'trs_time'
        ]


class ComplaintDetailSerializer(serializers.ModelSerializer):
    submitted_by = serializers.CharField(source='submitted_by.username', read_only=True)
    complaint_type = serializers.CharField(source='complaint_type.name', read_only=True)
    is_actor = serializers.SerializerMethodField()

    class Meta:
        model = Complaint
        fields = [
            'id', 
            'status', 
            'submitted_by', 
            'complaint_type', 
            'created_at', 
            'is_actor'
        ]

    def get_is_actor(self, obj):
        return self.context.get('is_actor', False)
    
class ActionCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = ComplaintActionLog
        fields = ['action', 'remarks']

class CommentCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Comment
        fields = ['comment']
