from django.contrib.auth import get_user_model
from django.db.models import OuterRef, Subquery
from django.db.models.functions import Now

from .models import ComplaintActionLog

def get_overdue_complaints():
    latest_log_subquery = ComplaintActionLog.objects.filter(
        complaint_id=OuterRef('complaint_id')
    ).order_by('-trs_time')

    overdue_complaints = ComplaintActionLog.objects.filter(
        id=Subquery(latest_log_subquery.values('id')[:1]),
        mark_level=1,
        action='initiated',
        complaint__resolution_time__lte=Now(),
        complaint__resolution_time__isnull=False,
    ).select_related('complaint')

    return [log.complaint for log in overdue_complaints]

def escalate_complaint(complaint):
    user_model = get_user_model()
    
    sys_user = user_model.objects.filter(groups__name="System").first()
    manager = user_model.objects.filter(groups__name="Manager").first()

    ComplaintActionLog.objects.create(
        complaint=complaint,
        mark_level=2,
        marked_to=manager,
        marked_by=sys_user,
        order_by=sys_user,
        action="on-hold"
    )
