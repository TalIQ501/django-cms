import django_tables2 as tables

from django.utils.html import format_html
from django.urls import reverse

from config.utils import table_actions

from .models import Office, OfficeType, Building, OfficeAllocation

class OfficeTypeTable(tables.Table):
    actions = tables.Column(empty_values=(), orderable=False)

    class Meta:
        model = OfficeType
        template_name = 'django_tables2/bootstrap.html'
        fields = ("name", "trs_time")

    def render_actions(self, record):
        edit_url = reverse("offices:types-edit", args=[record.id])
        delete_url = reverse("offices:types-delete", args=[record.id])
            
        return table_actions(
            edit_url=edit_url,
            delete_url=delete_url,
            label="Office Type"
        )

class BuildingTable(tables.Table):
    actions = tables.Column(empty_values=(), orderable=False)

    class Meta:
        model = Building
        template_name = 'django_tables2/bootstrap.html'
        fields = ("name", "address")

    def render_actions(self, record):
        edit_url = reverse("offices:buildings-edit", args=[record.id])
        delete_url = reverse("offices:buildings-delete", args=[record.id])
            
        return table_actions(
            edit_url=edit_url,
            delete_url=delete_url,
            label="Building"
        )

class OfficeTable(tables.Table):
    actions = tables.Column(empty_values=(), orderable=False)

    class Meta:
        model = Office
        template_name = 'django_tables2/bootstrap.html'
        fields = ("office_no", "floor_no", "office_status", "office_type", "building")

    def render_actions(self, record):
        edit_url = reverse("offices:edit", args=[record.id])
        delete_url = reverse("offices:delete", args=[record.id])
            
        return table_actions(
            edit_url=edit_url,
            delete_url=delete_url,
            label="Office"
        )
    
class OfficeAllocationTable(tables.Table):
    actions = tables.Column(empty_values=(), orderable=False)

    class Meta:
        model = OfficeAllocation
        template_name = 'django_tables2/bootstrap.html'
        fields = (
            'office', 
            'company', 
            'start_date', 
            'end_date'
        )

    def render_actions(self, record):
        edit_url = reverse("offices:allocations-edit", args=[record.id])
        delete_url = reverse("offices:allocations-delete", args=[record.id])
            
        return table_actions(
            edit_url=edit_url,
            delete_url=delete_url,
            label="Office Allocation"
        )