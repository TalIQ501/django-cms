import django_tables2 as tables

from django.urls import reverse

from config.utils import table_actions

from .models import Office, OfficeAllocation


class OfficeTable(tables.Table):
    actions = tables.Column(empty_values=(), orderable=False)

    class Meta:
        model = Office
        template_name = 'django_tables2/bootstrap.html'
        fields = ("office_no", "floor_no", "office_status")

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