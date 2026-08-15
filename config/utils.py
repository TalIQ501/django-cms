from django.utils.safestring import mark_safe
from django.template.loader import render_to_string


def table_actions(edit_url, delete_url, label):
    return mark_safe(render_to_string("shared/partials/table_actions.html", {
        "edit_url": edit_url,
        "delete_url": delete_url,
        "label": label
    }))