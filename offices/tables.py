import django_tables2 as tables

from django.utils.html import format_html
from django.urls import reverse

from .models import Office, OfficeType, Building

class OfficeTypeTable(tables.Table):
    actions = tables.Column(empty_values=(), orderable=False)

    class Meta:
        model = OfficeType
        template_name = 'django_tables2/bootstrap.html'
        fields = ("name", "trs_time")

    def render_actions(self, record):
        edit_url = reverse("offices:office-types-edit", args=[record.id])
        delete_url = reverse("offices:office-types-delete", args=[record.id])
            
        return(format_html(
            '''
            <a class="btn btn-sm btn-primary" href="{}">Edit</a>
            <a class="btn btn-sm btn-danger ms-1" href="{}">Delete</a>
            ''',
            edit_url,
            delete_url
        ))

class BuildingTable(tables.Table):
    actions = tables.Column(empty_values=(), orderable=False)

    class Meta:
        model = Building
        template_name = 'django_tables2/bootstrap.html'
        fields = ("name", "address")

    def render_actions(self, record):
        edit_url = reverse("offices:buildings-edit", args=[record.id])
        delete_url = reverse("offices:buildings-delete", args=[record.id])
            
        return(format_html(
            '''
            <a class="btn btn-sm btn-primary" href="{}">Edit</a>
            <a class="btn btn-sm btn-danger ms-1" href="{}">Delete</a>
            ''',
            edit_url,
            delete_url
        ))

class OfficeTable(tables.Table):
    actions = tables.Column(empty_values=(), orderable=False)

    class Meta:
        model = Office
        template_name = 'django_tables2/bootstrap.html'
        fields = ("office_no", "floor_no", "office_status", "office_type", "building")

    def render_actions(self, record):
        edit_url = reverse("offices:offices-edit", args=[record.id])
        delete_url = reverse("offices:offices-delete", args=[record.id])
            
        return(format_html(
            '''
            <a class="btn btn-sm btn-primary" href="{}">Edit</a>
            <a class="btn btn-sm btn-danger ms-1" href="{}">Delete</a>
            ''',
            edit_url,
            delete_url
        ))