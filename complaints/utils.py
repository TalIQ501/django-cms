from django.utils.safestring import mark_safe
from django.template.loader import render_to_string

from .models import ComplaintActionLog

def complaint_table_actions(details_url, logs_url):
    return mark_safe(render_to_string("partials/complaint_table_actions.html", {
        "details_url": details_url,
        "logs_url": logs_url,
    }))

def compute_is_actor(user, complaint, last_log):
    is_coordinator = user.groups.filter(name="Coordinator").exists()
    is_manager = user.groups.filter(name="Manager").exists()
    is_admin = user.groups.filter(name="Admin").exists()
    is_initiator = user.groups.filter(name="Initiator").exists()

    is_marked = ComplaintActionLog.objects.filter(
        complaint=complaint, marked_to=user
    ).order_by("-trs_time").first()

    return (
        last_log is not None
        and is_marked
        and (
            (last_log.mark_level == 1 and is_coordinator)
            or (last_log.mark_level == 2 and is_manager)
            or (last_log.mark_level == 3 and is_admin)
            or (last_log.mark_level == 0 and is_initiator)
        )
    )