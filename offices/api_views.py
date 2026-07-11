from django.http import JsonResponse

from .models import OfficeAllocation

def get_office_allocations_api(request):
    office_allocs = OfficeAllocation.objects.all()

    active_param = request.GET.get('active')

    if company_id := request.GET.get('company'):
        office_allocs = office_allocs.filter(company=company_id)
    if active_param is not None:
        is_active = active_param.lower() == 'true'
        office_allocs = office_allocs.filter(end_date__isnull=is_active)

    data = [
        {'id': obj.id, 'name': str(obj)}
        for obj in office_allocs
    ]

    return JsonResponse(data, safe=False)
    