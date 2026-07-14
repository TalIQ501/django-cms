from django.http import JsonResponse

from .models import ComplaintCategory, ComplaintSubCategory, ComplaintType

def get_complaint_categories_api(request):
    categories = ComplaintCategory.objects.all().values('id', 'name')

    return JsonResponse(
        list(categories),
        safe=False
    )

def get_complaint_subcategories_api(request):
    category_id = request.GET.get('category_id')

    subcategories = ComplaintSubCategory.objects.filter(
        complaint_category_id = category_id
    ).values('id', 'name')

    return JsonResponse(
        list(subcategories),
        safe=False        
    )

def get_complaint_types_api(request):
    subcategory_id = request.GET.get('subcategory_id')

    subcategories = ComplaintType.objects.filter(
        complaint_subcategory_id = subcategory_id
    ).values('id', 'name')

    return JsonResponse(
        list(subcategories),
        safe=False        
    )