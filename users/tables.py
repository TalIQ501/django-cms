from django.utils.html import format_html

import django_tables2 as tables

from .models import User


class UserTable(tables.Table):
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

    def render_role(self, record):
        group = record.groups.first()
        return group.name if group else '--'
