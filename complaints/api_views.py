from django.shortcuts import get_object_or_404
from django.db import transaction
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated

from .utils import compute_is_actor
from .models import (
    ComplaintCategory,
    ComplaintSubCategory,
    ComplaintType,
    Complaint,
    ComplaintActionLog,
    Comment
)
from .serializers import (
    ComplaintCategorySerializer,
    ComplaintSubCategorySerializer,
    ComplaintTypeSerializer,
    ComplaintListSerializer,
    ComplaintCreateSerializer,
    ComplaintActionLogSerializer,
    ActionCreateSerializer,
    CommentSerializer,
    CommentCreateSerializer,
)


class ComplaintCategoryList(APIView):
    permission_classes = [IsAuthenticated]
    required_permission = 'complaints.view_complaintcategory'

    def get(self, request):
        categories = ComplaintCategory.objects.all()
        return Response(ComplaintCategorySerializer(categories, many=True).data)


class ComplaintCategoryCreate(APIView):
    permission_classes = [IsAuthenticated]
    required_permission = 'complaints.add_complaintcategory'

    def post(self, request):
        serializer = ComplaintCategorySerializer(data=request.data)

        if not serializer.is_valid():
            return Response(serializer.errors, status=400)

        try:
            category = serializer.save(added_by=request.user)
        except Exception as e:
            return Response({"error": f'Unexpected error occured: {e}'}, status=500)
            #return Response({"detail": "Unexpected error occurred."}, status=500)

        return Response(ComplaintCategorySerializer(category).data, status=201)


class ComplaintCategoryUpdate(APIView):
    permission_classes = [IsAuthenticated]
    required_permission = 'complaints.change_complaintcategory'

    def patch(self, request, pk):
        category = get_object_or_404(ComplaintCategory, id=pk)
        serializer = ComplaintCategorySerializer(category, data=request.data, partial=True)

        if not serializer.is_valid():
            return Response(serializer.errors, status=400)

        try:
            serializer.save()
        except Exception as e:
            return Response({"error": f'Unexpected error occured: {e}'}, status=500)
        
        return Response(serializer.data)


class ComplaintCategoryDelete(APIView):
    permission_classes = [IsAuthenticated]
    required_permission = 'complaints.delete_complaintcategory'

    def delete(self, request, pk):
        category = get_object_or_404(ComplaintCategory, id=pk)

        try:
            category.delete()
        except Exception as e:
            return Response({"error": f'Unexpected error occured: {e}'}, status=500)
        
        return Response(status=204)
    
class ComplaintSubCategoryList(APIView):
    permission_classes = [IsAuthenticated]
    required_permission = 'complaints.view_complaintsubcategory'

    def get(self, request):
        try:
            categories = request.query_params.getlist('category')

            subcategories = ComplaintSubCategory.objects.all()
            
            if categories:
                subcategories = subcategories.filter(complaint_category__in=categories)
        except Exception as e:
            return Response({"error": f'Unexpected error occured: {e}'}, status=500)

        return Response(ComplaintSubCategorySerializer(subcategories, many=True).data)


class ComplaintSubCategoryCreate(APIView):
    permission_classes = [IsAuthenticated]
    required_permission = 'complaints.add_complaintsubcategory'

    def post(self, request):
        serializer = ComplaintSubCategorySerializer(data=request.data)

        if not serializer.is_valid():
            return Response(serializer.errors, status=400)

        try:
            subcategory = serializer.save(added_by=request.user)
        except Exception as e:
            return Response({"error": f'Unexpected error occured: {e}'}, status=500)

        return Response(ComplaintSubCategorySerializer(subcategory).data, status=201)


class ComplaintSubCategoryUpdate(APIView):
    permission_classes = [IsAuthenticated]
    required_permission = 'complaints.change_complaintsubcategory'

    def patch(self, request, pk):
        subcategory = get_object_or_404(ComplaintSubCategory, id=pk)
        serializer = ComplaintSubCategorySerializer(subcategory, data=request.data, partial=True)

        if not serializer.is_valid():
            return Response(serializer.errors, status=400)

        try:
            serializer.save()
        except Exception as e:
            return Response({"error": f'Unexpected error occured: {e}'}, status=500)
        
        return Response(serializer.data)


class ComplaintSubCategoryDelete(APIView):
    permission_classes = [IsAuthenticated]
    required_permission = 'complaints.delete_complaintsubcategory'

    def delete(self, request, pk):
        subcategory = get_object_or_404(ComplaintSubCategory, id=pk)
        subcategory.delete()
        return Response(status=204)


class ComplaintTypeList(APIView):
    permission_classes = [IsAuthenticated]
    required_permission = 'complaints.view_complaint_type'


    def get(self, request):
        try:
            subcategories = request.query_params.getlist('subcategories')

            types = ComplaintType.objects.all()
                
            if subcategories:
                types = types.filter(complaint_subcategory__in=subcategories)

        except Exception as e:
            return Response({"error": f'Unexpected error occured: {e}'}, status=500)
        
        return Response(ComplaintTypeSerializer(types, many=True).data)


class ComplaintTypeCreate(APIView):
    permission_classes = [IsAuthenticated]
    required_permission = 'complaints.add_complainttype'

    def post(self, request):
        serializer = ComplaintTypeSerializer(data=request.data)

        if not serializer.is_valid():
            return Response(serializer.errors, status=400)

        try:
            complaint_type = serializer.save(added_by=request.user)
        except Exception as e:
            return Response({"error": f'Unexpected error occured: {e}'}, status=500)
        
        return Response(ComplaintTypeSerializer(complaint_type).data, status=201)


class ComplaintTypeUpdate(APIView):
    permission_classes = [IsAuthenticated]
    required_permission = 'complaints.change_complainttype'

    def patch(self, request, pk):
        complaint_type = get_object_or_404(ComplaintType, id=pk)
        serializer = ComplaintTypeSerializer(complaint_type, data=request.data, partial=True)

        if not serializer.is_valid():
            return Response(serializer.errors, status=400)

        try:
            serializer.save()
        except Exception as e:
            return Response({"error": f'Unexpected error occured: {e}'}, status=500)
        
        return Response(serializer.data)


class ComplaintTypeDelete(APIView):
    permission_classes = [IsAuthenticated]
    required_permission = 'complaints.delete_complainttype'

    def delete(self, request, pk):
        complaint_type = get_object_or_404(ComplaintType, id=pk)

        try:
            complaint_type.delete()
        except Exception as e:
            return Response({"error": f'Unexpected error occured: {e}'}, status=500)
        
        return Response(status=204)

    
class ComplaintList(APIView):
    permission_classes = [IsAuthenticated]
    required_permission = 'complaints.view_complaint'

    def get(self, request):
        try:
            user = request.user

            if user.is_superuser:
                queryset = Complaint.objects.all()
            elif user.groups.filter(name='Coordinator').exists():
                queryset = Complaint.objects.filter(
                    complaint_type__complaint_subcategory__complaint_category__active_user=user
                )
            elif user.groups.filter(name='Initiator').exists():
                queryset = Complaint.objects.filter(submitted_by=user)
            else:
                queryset = Complaint.objects.none()

        except Exception as e:
            return Response({"error": f'Unexpected error occured: {e}'}, status=500)

        return Response(ComplaintListSerializer(queryset, many=True).data)


class ComplaintCreate(APIView):
    permission_classes = [IsAuthenticated]
    required_permission = 'complaints.add_complaint'

    def post(self, request):
        serializer = ComplaintCreateSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=400)

        category_id = serializer.validated_data.pop('category_id')

        try:
            category = ComplaintCategory.objects.get(id=category_id)
        except ComplaintCategory.DoesNotExist:
            return Response({"detail": "Invalid complaint category selected."}, status=400)
        except Exception as e:
                    return Response({"error": f'Unexpected error occured: {e}'}, status=500)

        try:
            with transaction.atomic():
                complaint = serializer.save(submitted_by=request.user, status='ACTIVE')

                ComplaintActionLog.objects.create(
                    complaint=complaint,
                    marked_by=request.user,
                    marked_to=category.active_user,
                    mark_level=1,
                    order_by=request.user,
                    action='initiated',
                )
        except Exception:
            return Response({"detail": "Unexpected error occurred."}, status=500)

        return Response(ComplaintListSerializer(complaint).data, status=201)
    
class InboxList(APIView):
    permission_classes = [IsAuthenticated]
    required_permission = 'complaints.view_complaintactionlog'

    def get(self, request):
        try:
            queryset = ComplaintActionLog.objects.select_related(
                "complaint", "marked_by", "marked_to"
            ).order_by(
                "complaint_id", "-trs_time"
            ).distinct("complaint_id").filter(
                marked_to=request.user
            )
        except Exception as e:
            return Response({"error": f'Unexpected error occured: {e}'}, status=500)
        
        return Response(ComplaintActionLogSerializer(queryset, many=True).data)
    
class ComplaintDetail(APIView):
    permission_classes = [IsAuthenticated]
    required_permission = 'complaints.view_complaint'

    def get(self, request, complaint_id):
        try:
            complaint = get_object_or_404(Complaint, id=complaint_id)
            last_log = ComplaintActionLog.objects.filter(complaint=complaint).order_by("-trs_time").first()
            is_actor = compute_is_actor(request.user, complaint, last_log)

            data = ComplaintListSerializer(complaint).data
            data['is_actor'] = is_actor
        except Exception as e:
            return Response({"error": f'Unexpected error occured: {e}'}, status=500)
        
        return Response(data)


class ComplaintHistoryList(APIView):
    permission_classes = [IsAuthenticated]
    required_permission = 'complaints.view_complaintactionlog'

    def get(self, request, complaint_id):
        try:
            history_qs = ComplaintActionLog.objects.filter(complaint_id=complaint_id).order_by("-trs_time")
        except Exception as e:
            return Response({"error": f'Unexpected error occured: {e}'}, status=500)
        
        return Response(ComplaintActionLogSerializer(history_qs, many=True).data)


class CommentList(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, complaint_id):
        try:
            comments_qs = Comment.objects.filter(complaint_id=complaint_id).order_by("-trs_time")
        except Exception as e:
            return Response({"error": f'Unexpected error occured: {e}'}, status=500)
        
        return Response(CommentSerializer(comments_qs, many=True).data)


class ComplaintActionCreate(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, complaint_id):
        complaint = get_object_or_404(Complaint, id=complaint_id)
        last_log = ComplaintActionLog.objects.filter(complaint=complaint).order_by("-trs_time").first()

        is_actor = ComplaintDetail()._compute_is_actor(request.user, complaint, last_log)

        if not is_actor:
            return Response({"detail": "Not permitted to act on this complaint"}, status=403)

        serializer = ActionCreateSerializer(data=request.data)
        
        if not serializer.is_valid():
            return Response(serializer.errors, status=400)

        try:
            marked_to = None
            mark_level = last_log.mark_level
            if last_log.mark_level == 1:
                marked_to = complaint.submitted_by
                mark_level = 0 if serializer.validated_data['action'] == "resolved" else 1

            action_log = serializer.save(
                marked_by=request.user,
                order_by=request.user,
                complaint=last_log.complaint,
                marked_to=marked_to,
                mark_level=mark_level,
            )
        except Exception:
            return Response({"detail": "Unexpected error occurred"}, status=500)

        return Response(ComplaintActionLogSerializer(action_log).data, status=201)


class CommentCreate(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, complaint_id):
        last_log = ComplaintActionLog.objects.filter(complaint_id=complaint_id).order_by("-trs_time").first()
        if last_log is None:
            return Response({"detail": "Complaint has no action log yet."}, status=400)

        serializer = CommentCreateSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=400)

        try:
            comment = serializer.save(made_by=request.user, complaint=last_log.complaint)
        except Exception:
            return Response({"detail": "Unexpected error occurred."}, status=500)

        return Response(CommentSerializer(comment).data, status=201)