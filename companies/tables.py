import django_tables2 as tables

from django.utils.html import format_html
from django.urls import reverse

from config.utils import table_actions

from .models import Company

class CompanyTable(tables.Table):
    actions = tables.Column(empty_values=(), orderable=False)

    class Meta:
        model = Company
        template_name = 'django_tables2/bootstrap.html'
        fields = ("name", "abbr", "status")

    def render_actions(self, record):
        edit_url = reverse("companies:edit", args=[record.id])
        delete_url = reverse("companies:delete", args=[record.id])
            
        return table_actions(
            edit_url=edit_url,
            delete_url=delete_url,
            label="Company"
        )
    
