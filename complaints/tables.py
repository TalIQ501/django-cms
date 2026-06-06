import django_tables2 as tables

from django.utils.html import format_html
from django.urls import reverse

from .models import Complaint, ComplaintCategory, ComplaintSubCategory, ComplaintType, ComplaintActionLog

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
            
        return(format_html(
            '''
            <a class="btn btn-sm btn-primary" href="{}">Edit</a>
            <a class="btn btn-sm btn-danger ms-1" href="{}">Delete</a>
            ''',
            edit_url,
            delete_url
        ))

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
            
        return(format_html(
            '''
            <a class="btn btn-sm btn-primary" href="{}">Edit</a>
            <a class="btn btn-sm btn-danger ms-1" href="{}">Delete</a>
            ''',
            edit_url,
            delete_url
        ))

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
            
        return(format_html(
            '''
            <a class="btn btn-sm btn-primary" href="{}">Edit</a>
            <a class="btn btn-sm btn-danger ms-1" href="{}">Delete</a>
            ''',
            edit_url,
            delete_url
        ))
        
class ComplaintTable(tables.Table):
    actions = tables.Column(empty_values=(), orderable=False)

    class Meta:
        model = Complaint
        template_name = 'django_tables2/bootstrap.html'
        fields = (
            'date_registered',
            'submitted_by',
            'description',
            'ext_no',
            'complaint_type'
        )

    def render_actions(self, record):
        logs_url = reverse('complaints:logs', args=[record.id])

        return format_html(
            '<a class="btn btn-sm btn-primary" href="{}">History</a>',
            logs_url,
        )

class ComplaintHistoryTable(tables.Table):
    class Meta:
        model = ComplaintActionLog
        template_name = 'django_tables2/bootstrap.html'
        fields = (
            'mark_level',
            'trs_time',
            'action',
            'marked_to',
            'marked_by',
            'remarks'
        )