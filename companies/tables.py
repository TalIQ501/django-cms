import django_tables2 as tables

from django.utils.html import format_html
from django.urls import reverse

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
            
        return(format_html(
            '''
            <a class="btn btn-sm btn-primary" href="{}">Edit</a>
            <a class="btn btn-sm btn-danger ms-1" href="{}">Delete</a>
            ''',
            edit_url,
            delete_url
        ))
    
