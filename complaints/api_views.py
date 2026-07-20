from django.shortcuts import get_object_or_404

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated

from .models import ComplaintCategory, ComplaintSubCategory, ComplaintType, Complaint, ComplaintActionLog


class ComplaintCategoryList(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        categories = ComplaintCategory.objects.all().values('id', 'name')
        return Response(list(categories))


class ComplaintSubCategoryList(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        category_id = request.query_params.get('category_id')
        subcategories = ComplaintSubCategory.objects.filter(
            complaint_category_id=category_id
        ).values('id', 'name')
        return Response(list(subcategories))


class ComplaintTypeList(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        subcategory_id = request.query_params.get('subcategory_id')
        types = ComplaintType.objects.filter(
            complaint_subcategory_id=subcategory_id
        ).values('id', 'name')
        return Response(list(types))
    
class ComplaintsList(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user

        complaints = Complaint.objects.all()

        if user.role in ('Super Coordinator', 'Admin'):
            pass
        
        elif user.role == 'Coordinator':
            complaints = complaints.filter(complaint_type__complaint_subcategory__complaint_category__active_user=user)
        
        elif user.role == 'Initiator':
            complaints = complaints.filter(submitted_by=user)

        else:
            complaints = Complaint.objects.none()

        data = list(complaints.values())
        return Response(data)

class InboxList(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        return ComplaintActionLog.objects.select_related(
            "complaint",
            "marked_by",
            "marked_to"
        ).order_by(
            "complaint_id", 
            "-trs_time"
        ).distinct(
            "complaint_id"
        ).filter(
            marked_to=self.request.user
        )
    
class ComplaintDetail(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, complaint_id):
        user = request.user

        complaint = get_object_or_404(Complaint, id=complaint_id)

        last_log = (
            ComplaintActionLog.objects
            .filter(complaint=complaint)
            .order_by('-trs_time')
            .first()
        )

        is_actor = self._compute_is_actor(user, complaint, last_log)

        data = {
            complaint,
            is_actor
        }

    def _compute_is_actor(self, user, complaint, last_log):
        is_coordinator = user.groups.filter(name="Coordinator").exists()
        is_admin = user.groups.filter(name="Admin").exists()
        is_initiator = user.groups.filter(name="Initiator").exists()

        is_marked = (
            ComplaintActionLog.objects
            .filter(complaint=complaint, marked_to=user)
            .order_by("-trs_time")
            .first()
        )

        return (
            last_log is not None
            and is_marked
            and (
                (last_log.mark_level == 1 and is_coordinator)
                or (last_log.mark_level == 2 and is_admin)
                or (last_log.mark_level == 0 and is_initiator)
            )
        )