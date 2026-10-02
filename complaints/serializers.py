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
    marked_to = serializers.SerializerMethodField()
    marked_to_displayname = serializers.SerializerMethodField()
    mark_level = serializers.SerializerMethodField()
    mark_action = serializers.SerializerMethodField()

    resolution_time_display = serializers.DateTimeField(
        source='resolution_time',
        format='%Y-%m-%d %H:%M %Z',
        read_only=True
    )

    class Meta:
        model = Complaint
        fields = '__all__'

    def _latest_log(self, obj):
        logs = list(obj.complaintactionlog_set.all())
        return logs[0] if logs else None

    def get_status_current(self, obj):
        log = self._latest_log(obj)
        return log.action if log else None

    def get_marked_to(self, obj):
        log = self._latest_log(obj)
        return log.marked_to_id if log else None

    def get_marked_to_displayname(self, obj):
        log = self._latest_log(obj)
        return log.marked_to.username if log and log.marked_to else None

    def get_mark_level(self, obj):
        log = self._latest_log(obj)
        return log.mark_level if log else None

    def get_mark_action(self, obj):
        log= self._latest_log(obj)
        return log.mark_action if log else None


class ComplaintCreateSerializer(serializers.ModelSerializer):
    category_id = serializers.IntegerField(write_only=True, required=True)

    class Meta:
        model = Complaint
        exclude = [
            'submitted_by',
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
            'remarks',
            'mark_action'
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
    office_displayname = serializers.StringRelatedField(source='office_allocation.office', read_only=True)
    floor_no = serializers.CharField(source='office_allocation.office.get_floor_no_display', read_only=True)
    company_displayname = serializers.CharField(source='office_allocation.company.name', read_only=True)
    user_no = serializers.CharField(source='submitted_by.phone_number', read_only=True)

    image = serializers.CharField(source='office_allocation.company.image', read_only=True)

    marked_to_displayname = serializers.SerializerMethodField()
    status_current = serializers.SerializerMethodField()
    latest_action_trs = serializers.SerializerMethodField()

    class Meta:
        model = Complaint
        fields = '__all__'

    def _latest_log(self, obj):
        logs = list(obj.complaintactionlog_set.all())
        return logs[0] if logs else None

    def get_status_current(self, obj):
        log = self._latest_log(obj)
        return log.action if log else None

    def get_latest_action_trs(self, obj):
        log = self._latest_log(obj)
        return log.trs_time if log else None

    def get_marked_to_displayname(self, obj):
        log = self._latest_log(obj)
        return log.marked_to.username if log and log.marked_to else None