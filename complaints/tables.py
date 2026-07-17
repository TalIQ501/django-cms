import django_tables2 as tables

from django.utils.html import format_html
from django.urls import reverse

from config.utils import table_actions

from .models import Complaint, ComplaintCategory, ComplaintSubCategory, ComplaintType, ComplaintActionLog
from .utils import complaint_table_actions

class ComplaintTypeTable(tables.Table):
    actions = tables.Column(empty_values=(), orderable=False)

    class Meta:
        model = ComplaintType
        template_name = 'django_tables2/bootstrap.html'
        fields = (
            'name',
            'complaint_subcategory',
        )

    def render_actions(self, record):
        edit_url = reverse("complaints:types-edit", args=[record.id])
        delete_url = reverse("complaints:types-delete", args=[record.id])
            
        return table_actions(
            edit_url=edit_url,
            delete_url=delete_url,
            label="Complaint Types"
        )

class ComplaintSubCategoryTable(tables.Table):
    actions = tables.Column(empty_values=(), orderable=False)

    class Meta:
        model = ComplaintSubCategory
        template_name = 'django_tables2/bootstrap.html'
        fields = (
            'name',
            'complaint_category'
        )

    def render_actions(self, record):
        edit_url = reverse("complaints:subcategories-edit", args=[record.id])
        delete_url = reverse("complaints:subcategories-delete", args=[record.id])
            
        return table_actions(
            edit_url=edit_url,
            delete_url=delete_url,
            label="Complaint Sub-Categories"
        )

class ComplaintCategoryTable(tables.Table):
    actions = tables.Column(empty_values=(), orderable=False)

    class Meta:
        model = ComplaintCategory
        template_name = 'django_tables2/bootstrap.html'
        fields = (
            'name',
            'active_user'
        )

    def render_actions(self, record):
        edit_url = reverse("complaints:categories-edit", args=[record.id])
        delete_url = reverse("complaints:categories-delete", args=[record.id])
            
        return table_actions(
            edit_url=edit_url,
            delete_url=delete_url,
            label="Complaint Categories"
        )
        
class ComplaintTable(tables.Table):
    actions = tables.Column(empty_values=(), orderable=False)

    class Meta:
        model = Complaint
        template_name = 'django_tables2/bootstrap.html'
        fields = (
            'id',
            'date_registered',
            'submitted_by',
            'description',
            'ext_no',
            'complaint_type'
        )

    def render_actions(self, record):
        logs_url = reverse('complaints:logs', args=[record.id])
        details_url = reverse('complaints:details', args=[record.id])

        return complaint_table_actions(
            details_url=details_url,
            logs_url=logs_url,
        )
    
class InboxTable(tables.Table):
    actions = tables.Column(empty_values=(), orderable=False)

    class Meta:
        model = ComplaintActionLog
        template_name = 'django_tables2/bootstrap.html'
        fields = (
            'id',
            'mark_level',
            'trs_time',
            'action',
            'marked_to',
            'marked_by',
        )

    def render_actions(self, record):
        details_url = reverse('complaints:details', args=[record.complaint_id])

        return format_html(
            '<a class="btn btn-sm btn-primary" href="{}">View</a>',
            details_url,
        )

class ComplaintHistoryTable(tables.Table):
    class Meta:
        model = ComplaintActionLog
        template_name = 'django_tables2/bootstrap.html'
        fields = (
            'action',
            'trs_time',
            'marked_by'
        )

class RemarksTable(tables.Table):
    class Meta:
        model = ComplaintActionLog
        template_name = 'django_tables2/bootstrap.html'
        fields = (
            'action',
            'marked_by',
            'remarks'
        )