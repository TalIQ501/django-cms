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
    # active_user_displayname = serializers.StringRelatedField(source='active_user', read_only=True)

    class Meta:
        model = ComplaintCategory
        exclude = [
            'added_by',
            'active_user'
        ]


class ComplaintSubCategorySerializer(serializers.ModelSerializer):
    complaint_category_displayname = serializers.StringRelatedField(source='complaint_category')

    class Meta:
        model = ComplaintSubCategory
        fields = '__all__'
        read_only_fields = ['added_by']


class ComplaintTypeSerializer(serializers.ModelSerializer):
    complaint_subcategory_displayname = serializers.StringRelatedField(source='complaint_subcategory')

    class Meta:
        model = ComplaintType
        fields = '__all__'
        read_only_fields = ['added_by']


class ComplaintListSerializer(serializers.ModelSerializer):
    submitted_by_displayname = serializers.CharField(source='submitted_by.username', read_only=True)
    complaint_type = serializers.CharField(source='complaint_type.name', read_only=True)
    priority_displayname = serializers.CharField(source='get_priority_display', read_only=True)

    complaint_type_displayname = serializers.StringRelatedField(source='complaint_type')
    office_allocation_displayname = serializers.StringRelatedField(source='office_allocation')

    status_current = serializers.SerializerMethodField()

    resolution_time_display = serializers.DateTimeField(
        source='resolution_time',
        format='%Y-%m-%d %H:%M %Z',
        read_only=True
    )
    
    class Meta:
        model = Complaint
        fields = '__all__'
        

    def get_status_current(self, obj):
        logs = list(obj.complaintactionlog_set.all())
        return logs[0].action if logs else None

class ComplaintCreateSerializer(serializers.ModelSerializer):
    category_id = serializers.IntegerField(write_only=True, required=True)

    class Meta:
        model = Complaint
        exclude = [
            'submitted_by',
            'status',
            'resolution_time'
        ]


class ComplaintActionLogSerializer(serializers.ModelSerializer):
    marked_by_displayname = serializers.CharField(source='marked_by.username', read_only=True)
    marked_to_displayname = serializers.CharField(source='marked_to.username', read_only=True)

    class Meta:
        model = ComplaintActionLog
        exclude = [
            'order_by'
        ]


class ActionCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = ComplaintActionLog
        fields = [
            'action',
            'remarks'
        ]


class CommentSerializer(serializers.ModelSerializer):
    made_by_displayname = serializers.CharField(source='made_by.username', read_only=True)

    class Meta:
        model = Comment
        fields = [
            'id',
            'comment',
            'made_by',
            'made_by_displayname',
            'trs_time'
        ]


class CommentCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Comment
        fields = ['comment']


class FullReportSerializer(serializers.ModelSerializer):
    submitted_by_displayname = serializers.CharField(source='submitted_by.username', read_only=True)
    complaint_type = serializers.CharField(source='complaint_type.name', read_only=True)
    priority_displayname = serializers.CharField(source='get_priority_display', read_only=True)

    complaint_type_displayname = serializers.StringRelatedField(source='complaint_type')
    office_allocation_displayname = serializers.StringRelatedField(source='office_allocation')

    image = serializers.CharField(source='office_allocation.company.image', read_only=True)

    status_current = serializers.SerializerMethodField()

    class Meta:
        model = Complaint
        fields = '__all__'

    def get_status_current(self, obj):
        last_log = obj.complaintactionlog_set.order_by('-trs_time').first()
        return last_log.action if last_log else None