from django.utils.safestring import mark_safe
from django.template.loader import render_to_string
from django.db.models import OuterRef, Subquery

from .models import Complaint, ComplaintActionLog
from users.models import User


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


    return (
        last_log is not None
        and last_log.marked_to_id == user.id
        and (
            (last_log.mark_level == 1 and is_coordinator)
            or (last_log.mark_level == 2 and is_manager)
            or (last_log.mark_level == 3 and is_admin)
            or (last_log.mark_level == 0 and is_initiator)
        )
    )


def reassign_complaints(user, category):
    latest_mark_level = ComplaintActionLog.objects.filter(
        complaint=OuterRef('pk')
    ).order_by('-trs_time', '-pk').values('mark_level')[:1]

    complaints = Complaint.objects.filter(
        complaint_type__complaint_subcategory__complaint_category=category
    ).annotate(
        latest_mark_level=Subquery(latest_mark_level)
    ).filter(latest_mark_level=1)

    system_user = User.objects.filter(groups__name='System').first()

    if system_user is None:
        system_user = user

    new_logs = [
        ComplaintActionLog(
            complaint=complaint,
            marked_by=system_user,
            marked_to=user,
            mark_level=1,
            order_by=user,
            action='reassign',
            remarks=f'Reassigned to {user.username}'
        )
        for complaint in complaints
    ]

    return ComplaintActionLog.objects.bulk_create(new_logs)