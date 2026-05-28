from django.http import JsonResponse

from .models import ComplaintSubCategory, ComplaintType

def get_complaint_subcategories(request):
    category_id = request.GET('category_id')

    subcategories = ComplaintSubCategory.objects.filter(
        category_id = category_id
    ).values('id', 'name')

    return JsonResponse(
        list(subcategories),
        safe=False        
    )

def get_complaint_types(request):
    category_id = request.GET('category_id')

    subcategories = ComplaintSubCategory.objects.filter(
        category_id = category_id
    ).values('id', 'name')

    return JsonResponse(
        list(subcategories),
        safe=False        
    )