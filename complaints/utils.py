from django.utils.safestring import mark_safe
from django.template.loader import render_to_string

def complaint_table_actions(details_url, logs_url):
    return mark_safe(render_to_string("partials/complaint_table_actions.html", {
        "details_url": details_url,
        "logs_url": logs_url,
    }))