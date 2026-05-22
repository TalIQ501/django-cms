import django_tables2 as tables

from django.utils.html import format_html

from .models import Complaint, ComplaintCategory, ComplaintSubCategory, ComplaintType

class ComplaintTypeTable(tables.Table):
    actions = tables.Column(empty_values=(), orderable=False)

    class Meta:
        model = ComplaintType
        template_name = 'django_tables2/bootstrap.html'
        fields = [
            'name',
            'complaint_subcategory'
        ]

class ComplaintSubCategoryTable(tables.Table):
    actions = tables.Column(empty_values=(), orderable=False)

    class Meta:
        model = ComplaintSubCategory
        template_name = 'django_tables2/bootstrap.html'
        fields = [
            'name',
            'complaint_category'
        ]

class ComplaintCategoryTable(tables.Table):
    actions = tables.Column(empty_values=(), orderable=False)

    class Meta:
        model = ComplaintCategory
        template_name = 'django_tables2/bootstrap.html'
        fields = [
            'name',
            'active_user'
        ]