import django_tables2 as tables

from django.utils.html import format_html
from django.urls import reverse

from config.utils import table_actions

from .models import User


class UserTable(tables.Table):
    actions = tables.Column(empty_values=(), orderable=False)
    role = tables.Column(empty_values=(), orderable=False, accessor='groups')

    class Meta:
        model = User
        template_name = 'django_tables2/bootstrap.html'
        fields = (
            'username',
            'status',
            'phone_number',
        )
        sequence = [
            'username',
            'status',
            'role',
            'phone_number'
        ]

    def render_actions(self, record):
        edit_url = reverse("users:edit", args=[record.id])
        delete_url = reverse("users:delete", args=[record.id])

        return table_actions(
            edit_url=edit_url,
            delete_url=delete_url,
            label='Users'
        )

    def render_role(self, record):
        group = record.groups.first()
        return group.name if group else '--'
