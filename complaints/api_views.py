from django.shortcuts import get_object_or_404
from django.db import transaction, IntegrityError
from django.db.models import Count, F, Subquery, OuterRef, Prefetch, Q
from django.utils import timezone
from django.utils.dateparse import parse_date
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from datetime import datetime, time, timedelta
import logging

from config import settings
from users.models import User
from users.permissions import HasModelPermission, AllowAny
from .utils import compute_is_actor
from .models import (
    ComplaintCategory, ComplaintSubCategory, ComplaintType,
    Complaint, ComplaintActionLog, Comment,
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
    FullReportSerializer,
)

logger = logging.getLogger(__name__)


# ---------- ComplaintCategory ----------

class ComplaintCategoryList(APIView):
    permission_classes = [IsAuthenticated, HasModelPermission]
    required_permission = 'complaints.view_complaintcategory'

    def get(self, request):
        try:
            categories = ComplaintCategory.objects.select_related('active_user').order_by('name')
            return Response(ComplaintCategorySerializer(categories, many=True).data)
        except Exception as e:
            logger.exception("Failed to list complaint categories")
            return Response({"detail": f"Unexpected error occurred: {e}"}, status=500)


class ComplaintCategoryCreate(APIView):
    permission_classes = [IsAuthenticated, HasModelPermission]
    required_permission = 'complaints.add_complaintcategory'

    def post(self, request):
        serializer = ComplaintCategorySerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=400)

        try:
            category = serializer.save(added_by=request.user)
        except IntegrityError as i:
            return Response({"detail": f"A category with this data already exists: {i}"}, status=409)
        except Exception as e:
            logger.exception("Failed to create complaint category")
            return Response({"detail": f"Unexpected error occurred: {e}"}, status=500)

        return Response(ComplaintCategorySerializer(category).data, status=201)


class ComplaintCategoryUpdate(APIView):
    permission_classes = [IsAuthenticated, HasModelPermission]
    required_permission = 'complaints.change_complaintcategory'

    def patch(self, request, pk):
        try:
            category = get_object_or_404(ComplaintCategory, id=pk)
        except Exception:
            return Response({"detail": "Complaint category not found."}, status=404)

        serializer = ComplaintCategorySerializer(category, data=request.data, partial=True)
        if not serializer.is_valid():
            return Response(serializer.errors, status=400)

        try:
            serializer.save()
        except IntegrityError:
            return Response({"detail": "A category with this data already exists."}, status=409)
        except Exception as e:
            logger.exception("Failed to update complaint category %s", pk)
            return Response({"detail": f"Unexpected error occurred: {e}"}, status=500)

        return Response(serializer.data)


class ComplaintCategoryDelete(APIView):
    permission_classes = [IsAuthenticated, HasModelPermission]
    required_permission = 'complaints.delete_complaintcategory'

    def delete(self, request, pk):
        try:
            category = get_object_or_404(ComplaintCategory, id=pk)
        except Exception:
            return Response({"detail": "Complaint category not found."}, status=404)

        try:
            category.delete()
        except IntegrityError:
            return Response({"detail": "Cannot delete: category is referenced elsewhere."}, status=409)
        except Exception as e:
            logger.exception("Failed to delete complaint category %s", pk)
            return Response({"detail": f"Unexpected error occurred: {e}"}, status=500)

        return Response(status=204)


# ---------- ComplaintSubCategory ----------

class ComplaintSubCategoryList(APIView):
    permission_classes = [IsAuthenticated, HasModelPermission]
    required_permission = 'complaints.view_complaintsubcategory'

    def get(self, request):
        try:
            categories = request.query_params.getlist('category')

            subcategories = ComplaintSubCategory.objects.select_related('complaint_category')
            if categories:
                subcategories = subcategories.filter(complaint_category__in=categories)

            subcategories.order_by('complaint_category', 'name')

            return Response(ComplaintSubCategorySerializer(subcategories, many=True).data)
        except Exception as e:
            logger.exception("Failed to list complaint subcategories")
            return Response({"detail": f"Unexpected error occurred: {e}"}, status=500)


class ComplaintSubCategoryCreate(APIView):
    permission_classes = [IsAuthenticated, HasModelPermission]
    required_permission = 'complaints.add_complaintsubcategory'

    def post(self, request):
        serializer = ComplaintSubCategorySerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=400)

        try:
            subcategory = serializer.save(added_by=request.user)
        except IntegrityError:
            return Response({"detail": "A subcategory with this data already exists."}, status=409)
        except Exception as e:
            logger.exception("Failed to create complaint subcategory")
            return Response({"detail": f"Unexpected error occurred: {e}"}, status=500)

        return Response(ComplaintSubCategorySerializer(subcategory).data, status=201)


class ComplaintSubCategoryUpdate(APIView):
    permission_classes = [IsAuthenticated, HasModelPermission]
    required_permission = 'complaints.change_complaintsubcategory'

    def patch(self, request, pk):
        try:
            subcategory = get_object_or_404(ComplaintSubCategory, id=pk)
        except Exception:
            return Response({"detail": "Complaint subcategory not found."}, status=404)

        serializer = ComplaintSubCategorySerializer(subcategory, data=request.data, partial=True)
        if not serializer.is_valid():
            return Response(serializer.errors, status=400)

        try:
            serializer.save()
        except IntegrityError:
            return Response({"detail": "A subcategory with this data already exists."}, status=409)
        except Exception as e:
            logger.exception("Failed to update complaint subcategory %s", pk)
            return Response({"detail": f"Unexpected error occurred. {e}"}, status=500)

        return Response(serializer.data)


class ComplaintSubCategoryDelete(APIView):
    permission_classes = [IsAuthenticated, HasModelPermission]
    required_permission = 'complaints.delete_complaintsubcategory'

    def delete(self, request, pk):
        try:
            subcategory = get_object_or_404(ComplaintSubCategory, id=pk)
        except Exception:
            return Response({"detail": "Complaint subcategory not found."}, status=404)

        try:
            subcategory.delete()
        except IntegrityError:
            return Response({"detail": "Cannot delete: subcategory is referenced elsewhere."}, status=409)
        except Exception as e:
            logger.exception("Failed to delete complaint subcategory %s", pk)
            return Response({"detail": f"Unexpected error occurred: {e}"}, status=500)

        return Response(status=204)


# ---------- ComplaintType ----------

class ComplaintTypeList(APIView):
    permission_classes = [IsAuthenticated, HasModelPermission]
    required_permission = 'complaints.view_complainttype'

    def get(self, request):
        try:
            subcategories = request.query_params.getlist('subcategories')

            types = ComplaintType.objects.select_related('complaint_subcategory')
            if subcategories:
                types = types.filter(complaint_subcategory__in=subcategories)

            types.order_by('complaint_subcategory', 'name')

            return Response(ComplaintTypeSerializer(types, many=True).data)
        except Exception as e:
            logger.exception("Failed to list complaint types")
            return Response({"detail": f"Unexpected error occurred: {e}"}, status=500)


class ComplaintTypeCreate(APIView):
    permission_classes = [IsAuthenticated, HasModelPermission]
    required_permission = 'complaints.add_complainttype'

    def post(self, request):
        serializer = ComplaintTypeSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=400)

        try:
            complaint_type = serializer.save(added_by=request.user)
        except IntegrityError:
            return Response({"detail": "A complaint type with this data already exists."}, status=409)
        except Exception as e:
            logger.exception("Failed to create complaint type")
            return Response({"detail": f"Unexpected error occurred: {e}"}, status=500)

        return Response(ComplaintTypeSerializer(complaint_type).data, status=201)


class ComplaintTypeUpdate(APIView):
    permission_classes = [IsAuthenticated, HasModelPermission]
    required_permission = 'complaints.change_complainttype'

    def patch(self, request, pk):
        try:
            complaint_type = get_object_or_404(ComplaintType, id=pk)
        except Exception:
            return Response({"detail": "Complaint type not found."}, status=404)

        serializer = ComplaintTypeSerializer(complaint_type, data=request.data, partial=True)
        if not serializer.is_valid():
            return Response(serializer.errors, status=400)

        try:
            serializer.save()
        except IntegrityError:
            return Response({"detail": "A complaint type with this data already exists."}, status=409)
        except Exception as e:
            logger.exception("Failed to update complaint type %s", pk)
            return Response({"detail": f"Unexpected error occurred: {e}"}, status=500)

        return Response(serializer.data)


class ComplaintTypeDelete(APIView):
    permission_classes = [IsAuthenticated, HasModelPermission]
    required_permission = 'complaints.delete_complainttype'

    def delete(self, request, pk):
        try:
            complaint_type = get_object_or_404(ComplaintType, id=pk)
        except Exception:
            return Response({"detail": "Complaint type not found."}, status=404)

        try:
            complaint_type.delete()
        except IntegrityError:
            return Response({"detail": "Cannot delete: complaint type is referenced elsewhere."}, status=409)
        except Exception as e:
            logger.exception("Failed to delete complaint type %s", pk)
            return Response({"detail": f"Unexpected error occurred: {e}"}, status=500)

        return Response(status=204)


# ---------- Complaint ----------


class ComplaintList(APIView):
    permission_classes = [IsAuthenticated, HasModelPermission]
    required_permission = 'complaints.view_complaint'

    def get(self, request):
        try:
            user = request.user

            complaints = Complaint.objects.select_related(
                'submitted_by', 'complaint_type', 'office_allocation'
            ).prefetch_related(
                Prefetch(
                    'complaintactionlog_set',
                    queryset=ComplaintActionLog.objects.select_related('marked_to').order_by('-trs_time'),
                )
            ).order_by('-trs_time')

            if user.is_superuser or user.groups.filter(name__in=['Super-Coordinator', 'Manager']).exists():
                pass
            elif user.groups.filter(name='Coordinator').exists():
                complaints = complaints.filter(
                    complaint_type__complaint_subcategory__complaint_category__active_user=user
                )
            elif user.groups.filter(name='Initiator').exists():
                complaints = complaints.filter(submitted_by=user)
            else:
                complaints = Complaint.objects.none()

            return Response(ComplaintListSerializer(complaints, many=True).data)
        except Exception:
            logger.exception("Failed to list complaints")
            return Response({"detail": "Unexpected error occurred."}, status=500)


class ComplaintCreate(APIView):
    permission_classes = [IsAuthenticated, HasModelPermission]
    required_permission = 'complaints.add_complaint'

    def post(self, request):
        data = request.data
        serializer = ComplaintCreateSerializer(data=data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=400)
        
        category_id = serializer.validated_data.pop('category_id')

        try:
            category = ComplaintCategory.objects.get(id=category_id)
        except ComplaintCategory.DoesNotExist:
            return Response({"detail": "Invalid complaint category selected."}, status=400)

        active_user = category.active_user

        if active_user is None:
            active_user = User.objects.filter(groups__name='System').first()

        try:
            with transaction.atomic():
                now = timezone.now()
                resolution_hours = serializer.validated_data.get('resolution_hours', 1)

                complaint = serializer.save(
                    submitted_by=request.user,
                    resolution_time=now + timedelta(hours=resolution_hours),
                )

                ComplaintActionLog.objects.create(
                    complaint=complaint,
                    marked_by=request.user,
                    marked_to=active_user,
                    mark_level=1,
                    mark_action='mark',
                    order_by=request.user,
                    action='initiated',
                    remarks='Complaint registered'
                )
        except IntegrityError as e:
            return Response({"detail": f"Could not create complaint due to a data conflict: {e}"}, status=409)
        except Exception as e:
            logger.exception("Failed to create complaint")
            return Response({"detail": f"Unexpected error occurred: {e}"}, status=500)

        return Response(ComplaintListSerializer(complaint).data, status=201)


class InboxList(APIView):
    permission_classes = [IsAuthenticated, HasModelPermission]
    required_permission = 'complaints.view_complaintactionlog'

    def get(self, request):
        try:
            user = request.user

            latest_log_marked_to = ComplaintActionLog.objects.filter(
                complaint=OuterRef('pk')
            ).order_by('-trs_time').values('marked_to_id')[:1]

            complaints = Complaint.objects.select_related(
                'submitted_by', 'complaint_type', 'office_allocation'
            ).prefetch_related(
                Prefetch(
                    'complaintactionlog_set',
                    queryset=ComplaintActionLog.objects.select_related('marked_to').order_by('-trs_time'),
                )
            ).annotate(
                current_marked_to=Subquery(latest_log_marked_to)
            ).filter(current_marked_to=user.id).order_by('-trs_time')

            serialized = ComplaintListSerializer(complaints, many=True).data

            grouped = {}
            for entry in serialized:
                status = entry.get('status_current', 'unknown')
                grouped.setdefault(status, []).append(entry)

            return Response(grouped)
        except Exception:
            logger.exception("Failed to list inbox")
            return Response({"detail": "Unexpected error occurred."}, status=500)


class ComplaintDetail(APIView):
    permission_classes = [IsAuthenticated, HasModelPermission]
    required_permission = 'complaints.view_complaint'

    def get(self, request, complaint_id):
        try:
            complaint = get_object_or_404(
                Complaint.objects.select_related(
                    'complaint_type__complaint_subcategory__complaint_category__active_user',
                    'submitted_by', 'office_allocation',
                ).prefetch_related(
                    Prefetch(
                        'complaintactionlog_set',
                        queryset=ComplaintActionLog.objects.select_related('marked_to').order_by('-trs_time'),
                    )
                ),
                id=complaint_id,
            )
        except Exception:
            return Response({"detail": "Complaint not found."}, status=404)

        try:
            logs = list(complaint.complaintactionlog_set.all())
            last_log = logs[0] if logs else None

            if last_log is None:
                return Response({"detail": "No logs for complaint found"}, status=404)

            is_actor = compute_is_actor(request.user, complaint, last_log)

            # active_user = None
            # if complaint.complaint_type:
            #     active_user = complaint.complaint_type.complaint_subcategory.complaint_category.active_user

            data = ComplaintListSerializer(complaint).data
            data['is_actor'] = is_actor
            #data['assigned_to'] = active_user.username if active_user else None

            return Response(data)
        except Exception:
            logger.exception("Failed to fetch complaint detail %s", complaint_id)
            return Response({"detail": "Unexpected error occurred."}, status=500)


class ComplaintHistoryList(APIView):
    permission_classes = [IsAuthenticated, HasModelPermission]
    required_permission = 'complaints.view_complaintactionlog'

    def get(self, request, complaint_id):
        try:
            if not Complaint.objects.filter(id=complaint_id).exists():
                return Response({"detail": "Complaint not found"}, status=404)

            history_qs = ComplaintActionLog.objects.select_related(
                'marked_by', 'marked_to'
            ).filter(complaint_id=complaint_id).order_by("-trs_time")

            return Response(ComplaintActionLogSerializer(history_qs, many=True).data)
        except Exception as e:
            logger.exception("Failed to fetch complaint history %s", complaint_id)
            return Response({"detail": f"Unexpected error occurred: {e}"}, status=500)


class CommentList(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, complaint_id):
        try:
            comments_qs = Comment.objects.select_related('made_by').filter(complaint_id=complaint_id).order_by("-trs_time")
            return Response(CommentSerializer(comments_qs, many=True).data)
        except Exception as e:
            logger.exception("Failed to fetch comments for complaint %s", complaint_id)
            return Response({"detail": f"Unexpected error occurred: {e}"}, status=500)


class ComplaintActionCreate(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, complaint_id):
        try:
            complaint = get_object_or_404(Complaint, id=complaint_id)
        except Exception:
            return Response({"detail": "Complaint not found."}, status=404)

        try:
            last_log = ComplaintActionLog.objects.filter(complaint=complaint).order_by("-trs_time").first()
            if last_log is None:
                return Response({"detail": "No logs for complaint found"}, status=404)

            is_actor = compute_is_actor(request.user, complaint, last_log)
            if not is_actor:
                return Response({"detail": "Not permitted to act on this complaint"}, status=403)

            req_data = request.data

            if 'action' not in req_data:
                req_data = {**req_data, 'action': request.data.get('action', last_log.action)}

            if 'mark_action' not in req_data:
                if req_data['action'] in ['resolved', 'satisfactory']:
                    req_data = {**req_data, 'mark_action': request.data.get('mark_action', 'mark-back')}
                elif req_data['action'] == 'unsatisfactory':
                    req_data = {**req_data, 'mark_action': request.data.get('mark_action', 'mark')}
                else:
                    req_data = {**req_data, 'mark_action': request.data.get('mark_action', last_log.mark_action)}

            serializer = ActionCreateSerializer(data=req_data)
            if not serializer.is_valid():
                return Response(serializer.errors, status=400)

            requested_level = request.data.get('mark_level')
            if requested_level is not None:
                try:
                    requested_level = int(requested_level)
                    if requested_level not in (0, 1, 2):
                        return Response({"detail": "Invalid mark_level."}, status=400)
                except (TypeError, ValueError):
                    return Response({"detail": "mark_level must be an integer."}, status=400)

            action = serializer.validated_data.get('action')
            mark_level = last_log.mark_level
            marked_to = None
            mark_action = req_data['mark_action']

            if action == 'satisfactory':
                if mark_level != 0:
                    return Response({'detail': 'Cannot close complaint at current stage'}, status=412)
                mark_level = 0
                marked_to = User.objects.filter(groups__name='System').first()
                mark_action = 'mark-back'

            elif action == 'resolved':
                if mark_level not in (0, 1):
                    return Response({'detail': 'Cannot resolve complaint'}, status=412)
                mark_level = 0
                marked_to = complaint.submitted_by
                mark_action = 'mark-back'

            elif requested_level == 1 or action == 'unsatisfactory':
                if complaint.complaint_type is None:
                    return Response({"detail": "Complaint has no type assigned."}, status=400)
                marked_to = complaint.complaint_type.complaint_subcategory.complaint_category.active_user
                if marked_to is None:
                    marked_to = User.objects.filter(groups__name='System').first()
                mark_level = 1
                if action == 'unsatisfactory': 
                    mark_action = 'mark'

            elif requested_level == 2:
                manager = User.objects.filter(groups__name='Manager').first()
                if manager is None or manager.status != 'active':
                    return Response({"detail": "No manager available to forward to."}, status=424)
                mark_level = 2
                marked_to = manager
                mark_action = 'mark'

            else:
                marked_to = request.user
                mark_action = 'mark'

            if mark_action is None:
                return Response({"detail": "Could not determine mark_action for this transition."}, status=400)

            action_log = serializer.save(
                marked_by=request.user,
                order_by=request.user,
                complaint=last_log.complaint,
                marked_to=marked_to,
                mark_level=mark_level,
                mark_action=mark_action,
            )
        except IntegrityError:
            return Response({"detail": "Could not record action due to a data conflict."}, status=409)
        except Exception as e:
            logger.exception("Failed to create action log for complaint %s", complaint_id)
            return Response({"detail": f"Unexpected error occurred. {e}"}, status=500)

        return Response(ComplaintActionLogSerializer(action_log).data, status=201)


class ComplaintMarkGet(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, complaint_id):
        try:
            complaint = get_object_or_404(Complaint, id=complaint_id)
        except Exception:
            return Response({"detail": "Complaint not found."}, status=404)

        try:
            mark_action = request.GET.get("mark_action")
            mark_level = request.GET.get("level")

            if mark_action is None:
                return Response({"detail": "mark_action is required."}, status=400)

            if mark_level is None:
                return Response({"detail": "level is required."}, status=400)

            try:
                mark_level = int(mark_level) if mark_level is not None else None
            except ValueError:
                return Response({"detail": "level must be an integer."}, status=400)

            marked_user_id = None
            marked_user_displayname = None
            mark_level_displayname = None

            if mark_action == 'mark':
                mark_level = mark_level + 1

            elif mark_action == 'mark-back':
                mark_level = mark_level - 1
                

            else:
                return Response({"detail": "Action is invalid."}, status=400)

            if mark_level == 0:
                return Response({"detail": "Cannot mark Initiator" }, status=400)
            if mark_level not in (1, 2):
                return Response({"detail": "Invalid mark level given."}, status=400)

            elif mark_level == 1:
                coordinator = complaint.complaint_type.complaint_subcategory.complaint_category.active_user

                if coordinator is None:
                    coordinator = User.objects.filter(groups__name='System').first()
                marked_user_id = coordinator.id
                marked_user_displayname = coordinator.username
                mark_level_displayname = 'Coordinator'
            elif mark_level == 2:
                manager = User.objects.filter(groups__name='Manager').first()
                
                if manager is None or manager.status != 'active':
                    return Response({"detail": "Manager not available."}, status=424)
                
                marked_user_id = manager.id
                marked_user_displayname = manager.username
                mark_level_displayname = 'Manager'

            return Response({
                "marked_user": marked_user_id,
                "marked_user_displayname": marked_user_displayname,
                "mark_level": mark_level,
                "mark_level_displayname": mark_level_displayname,
                "mark_action": mark_action
            })

        except Exception as e:
            logger.exception("Failed to get complaint data %s", complaint_id)
            return Response({"detail": f"Unexpected error occurred: {e}"}, status=500)


class ComplaintMarkCreate(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, complaint_id):
        try:
            complaint = get_object_or_404(Complaint, id=complaint_id)
        except Exception:
            return Response({"detail": "Complaint not found."}, status=404)

        last_log = ComplaintActionLog.objects.filter(complaint=complaint).order_by("-trs_time").first()
        if last_log is None:
            return Response({"detail": "No logs for complaint found"}, status=404)

        is_actor = compute_is_actor(request.user, complaint, last_log)
        if not is_actor:
            return Response({"detail": "Not permitted to act on this complaint"}, status=403)

        if 'action' in request.data:
            req_data = request.data
        else:
            req_data = {**request.data, 'action': last_log.action}

        serializer = ActionCreateSerializer(data=req_data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=400)

        mark_action = req_data['mark_action']
        
        if mark_action is None:
            return Response({ "detail": "Mark action is empty" }, status=400)

        marked_to_id = request.data.get('marked_to')
        if marked_to_id is not None:
            try:
                marked_to = User.objects.get(id=marked_to_id)
            except User.DoesNotExist:
                return Response({"detail": "Invalid marked_user id."}, status=400)
        else:
            marked_to = None

        requested_level = request.data.get('mark_level')
        if requested_level is None:
            return Response({"detail": "Mark level not provided."}, status=400)

        try:
            requested_level = int(requested_level)
        except (TypeError, ValueError):
            return Response({"detail": "mark_level must be an integer."}, status=400)
        if requested_level not in (0, 1, 2, 3, 4, 5):
            return Response({"detail": "Invalid mark_level."}, status=400)

        try:
            action_log = serializer.save(
                marked_by=request.user,
                order_by=request.user,
                complaint=complaint,
                marked_to=marked_to,
                mark_level=requested_level,
                mark_action=mark_action
            )
        except IntegrityError:
            return Response({"detail": "Could not record action due to a data conflict."}, status=409)
        except Exception as e:
            logger.exception("Failed to create action log for complaint %s", complaint_id)
            return Response({"detail": f"Unexpected error occurre: {e}"}, status=500)

        return Response(ComplaintActionLogSerializer(action_log).data, status=201)


class CommentCreate(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, complaint_id):
        last_log = ComplaintActionLog.objects.filter(complaint_id=complaint_id).order_by("-trs_time").first()
        if last_log is None:
            return Response({"detail": "Complaint has no action log yet."}, status=409)

        serializer = CommentCreateSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=400)

        try:
            comment = serializer.save(made_by=request.user, complaint=last_log.complaint)
        except IntegrityError:
            return Response({"detail": "Could not create comment due to a data conflict."}, status=409)
        except Exception as e:
            logger.exception("Failed to create comment for complaint %s", complaint_id)
            return Response({"detail": f"Unexpected error occurred: {e}"}, status=500)

        return Response(CommentSerializer(comment).data, status=201)


class FullReport(APIView):
    permission_classes = [IsAuthenticated, HasModelPermission]
    required_permission = 'complaints.view_complaint'

    def get(self, request):
        try:
            start_date_str = request.query_params.get('start_date')
            end_date_str = request.query_params.get('end_date')

            user = request.user
            
            queryset = Complaint.objects.select_related(
                'submitted_by', 
                'complaint_type', 
                'office_allocation',
                'office_allocation__office', 
                'office_allocation__company',
            ).prefetch_related(
                Prefetch(
                    'complaintactionlog_set',
                    queryset=ComplaintActionLog.objects.select_related('marked_to').order_by('-trs_time'),
                )
            )
            
            if start_date_str:
                start_date = parse_date(start_date_str)
                if start_date is None:
                    return Response({"detail": "Invalid start_date. Use YYYY-MM-DD."}, status=400)
                queryset = queryset.filter(
                    date_registered__gte=datetime.combine(start_date, time.min)
                )
            
            if end_date_str:
                end_date = parse_date(end_date_str)
                if end_date is None:
                    return Response({"detail": "Invalid end_date. Use YYYY-MM-DD."}, status=400)
                queryset = queryset.filter(
                    date_registered__lte=datetime.combine(end_date, time.max)
                )

        
            if user.is_superuser or user.groups.filter(name__in=['Super-Coordinator', 'Manager']).exists():
                pass
            elif user.groups.filter(name='Coordinator').exists():
                queryset = queryset.filter(
                    complaint_type__complaint_subcategory__complaint_category__active_user=user
                )
            # elif user.groups.filter(name='Manager').exists():
            #     queryset = queryset.filter(
            #         Q(complaintactionlog__marked_to=user) 
            #         | Q(complaintactionlog__marked_by=user)
            #     ).distinct()
            elif user.groups.filter(name='Initiator').exists():
                queryset = queryset.filter(submitted_by=user)
            else:
                queryset = Complaint.objects.none()
        
            return Response(FullReportSerializer(queryset, many=True).data)


        except Exception as e:
            logger.exception("Failed to generate complaint report")
            return Response({"detail": f"Unexpected error occurred: {e}"}, status=500)


class GenericReport(APIView):
    permission_classes = [IsAuthenticated, HasModelPermission]
    required_permission = 'complaints.view_complaint'

    def get(self, request):
        try:
            start_date_str = request.query_params.get('start_date')
            end_date_str = request.query_params.get('end_date')

            queryset = Complaint.objects.all()

            if start_date_str:
                start_date = parse_date(start_date_str)
                if start_date is None:
                    return Response({"detail": "Invalid start_date. Use YYYY-MM-DD."}, status=400)
                queryset = queryset.filter(
                    date_registered__gte=datetime.combine(start_date, time.min)
                )

            if end_date_str:
                end_date = parse_date(end_date_str)
                if end_date is None:
                    return Response({"detail": "Invalid end_date. Use YYYY-MM-DD."}, status=400)
                queryset = queryset.filter(
                    date_registered__lte=datetime.combine(end_date, time.max)
                )

            complaint_ids = list(queryset.values_list('id', flat=True))
            total_complaints = len(complaint_ids)

            by_status = list(
                queryset.values('status').annotate(count=Count('id')).order_by('-count')
            )
            by_priority = list(
                queryset.values(priority_value='priority').annotate(count=Count('id')).order_by('priority')
            )
            by_category = list(
                queryset
                .annotate(category_name=F('complaint_type__complaint_subcategory__complaint_category__name'))
                .values('category_name')
                .annotate(count=Count('id'))
                .order_by('-count')
            )

            resolved_logs = ComplaintActionLog.objects.filter(
                complaint_id__in=complaint_ids, action='resolved'
            ).select_related('complaint')

            resolved_complaint_ids = set(resolved_logs.values_list('complaint_id', flat=True))
            resolved_count = len(resolved_complaint_ids)

            durations = [
                (log.trs_time - log.complaint.date_registered).total_seconds() / 3600
                for log in resolved_logs
            ]
            avg_resolution_hours = round(sum(durations) / len(durations), 2) if durations else None

            return Response({
                "period": {"start_date": start_date_str, "end_date": end_date_str},
                "total_complaints": total_complaints,
                "resolved_complaints": resolved_count,
                "unresolved_complaints": total_complaints - resolved_count,
                "average_resolution_hours": avg_resolution_hours,
                "by_status": by_status,
                "by_priority": by_priority,
                "by_category": by_category,
            })

        except Exception as e:
            logger.exception("Failed to generate complaint report")
            return Response({"detail": f"Unexpected error occurred: {e}"}, status=500)


class DetailedReport(APIView):
    permission_classes = [IsAuthenticated, HasModelPermission]
    required_permission = 'complaints.view_complaint'

    def get(self, request):
        try:
            start_date_str = request.query_params.get('start_date')
            end_date_str = request.query_params.get('end_date')

            if not start_date_str or not end_date_str:
                return Response({"detail": "start_date and end_date are required."}, status=400)

            start_date = parse_date(start_date_str)
            end_date = parse_date(end_date_str)
            if start_date is None or end_date is None:
                return Response({"detail": "Invalid date format. Use YYYY-MM-DD."}, status=400)

            start_dt = datetime.combine(start_date, time.min)
            end_dt = datetime.combine(end_date, time.max)

            user = request.user
            if user.is_superuser or user.groups.filter(name__in=['Super-Coordinator', 'Manager']).exists():
                base_queryset = Complaint.objects.all()
            elif user.groups.filter(name='Coordinator').exists():
                base_queryset = Complaint.objects.filter(
                    complaint_type__complaint_subcategory__complaint_category__active_user=user
                )
            elif user.groups.filter(name='Initiator').exists():
                base_queryset = Complaint.objects.filter(submitted_by=user)
            else:
                base_queryset = Complaint.objects.none()

            complaint_ids_in_range = (
                ComplaintActionLog.objects.filter(
                    trs_time__gte=start_dt, trs_time__lte=end_dt
                )
                .values_list('complaint_id', flat=True)
                .distinct()
            )

            queryset = base_queryset.filter(id__in=complaint_ids_in_range).select_related(
                'submitted_by', 'complaint_type',
                'complaint_type__complaint_subcategory__complaint_category__active_user',
            )

            total_complaints = queryset.count()

            by_priority = list(
                queryset.values('priority').annotate(count=Count('id')).order_by('priority')
            )
            by_category = list(
                queryset
                .annotate(category_name=F('complaint_type__complaint_subcategory__complaint_category__name'))
                .values('category_name')
                .annotate(count=Count('id'))
                .order_by('-count')
            )

            complaint_ids = list(queryset.values_list('id', flat=True))

            latest_actions = (
                ComplaintActionLog.objects.filter(complaint_id__in=complaint_ids)
                .order_by('complaint_id', '-trs_time')
                .distinct('complaint_id')
                .values('complaint_id', 'action')
            )
            latest_action_by_complaint = {row['complaint_id']: row['action'] for row in latest_actions}

            status_counts = {'resolved': 0, 'on_hold': 0, 'pending': 0}

            def resolve_status(action):
                if action in ('resolved', 'satisfactory'):
                    return 'resolved'
                if action == 'on_hold':
                    return 'on_hold'
                return 'pending'

            for action in latest_action_by_complaint.values():
                status_counts[resolve_status(action)] += 1

            complaints_detail = []
            for complaint in queryset.order_by('-date_registered'):
                history = (
                    ComplaintActionLog.objects.filter(complaint=complaint)
                    .select_related('marked_by', 'marked_to')
                    .order_by('-trs_time')
                )

                coordinator = None
                if complaint.complaint_type:
                    coordinator_user = (
                        complaint.complaint_type.complaint_subcategory.complaint_category.active_user
                    )
                    coordinator = coordinator_user.username if coordinator_user else None

                latest_action = latest_action_by_complaint.get(complaint.id)

                complaints_detail.append({
                    "id": complaint.id,
                    "description": complaint.description,
                    "priority": complaint.priority,
                    "date_registered": complaint.date_registered,
                    "submitted_by": complaint.submitted_by.username if complaint.submitted_by else None,
                    "complaint_type": complaint.complaint_type.name if complaint.complaint_type else None,
                    "status": resolve_status(latest_action),
                    "coordinator": coordinator,
                    "history": [
                        {
                            "action": log.action,
                            "remarks": log.remarks,
                            "mark_level": log.mark_level,
                            "marked_by": log.marked_by.username if log.marked_by else None,
                            "marked_to": log.marked_to.username if log.marked_to else None,
                            "trs_time": log.trs_time,
                        }
                        for log in history
                    ],
                })

            return Response({
                "period": {"start_date": start_date_str, "end_date": end_date_str},
                "total_complaints": total_complaints,
                "pending": status_counts['pending'],
                "resolved": status_counts['resolved'],
                "on_hold": status_counts['on_hold'],
                "by_priority": by_priority,
                "by_category": by_category,
                "complaints": complaints_detail,
            })

        except Exception:
            logger.exception("Failed to generate complaint report")
            return Response({"detail": "Unexpected error occurred."}, status=500)


class CompanyWiseReport(APIView):
    permission_classes = [IsAuthenticated, HasModelPermission]
    required_permission = 'complaints.view_complaint'

    def get(self, request):
        try:
            start_date_str = request.query_params.get('start_date')
            end_date_str = request.query_params.get('end_date')

            user = request.user

            queryset = Complaint.objects.select_related(
                'submitted_by', 'complaint_type', 'office_allocation', 'office_allocation__company'
            )

            if start_date_str:
                start_date = parse_date(start_date_str)
                if start_date is None:
                    return Response({"detail": "Invalid start_date. Use YYYY-MM-DD."}, status=400)
                queryset = queryset.filter(
                    date_registered__gte=datetime.combine(start_date, time.min)
                )

            if end_date_str:
                end_date = parse_date(end_date_str)
                if end_date is None:
                    return Response({"detail": "Invalid end_date. Use YYYY-MM-DD."}, status=400)
                queryset = queryset.filter(
                    date_registered__lte=datetime.combine(end_date, time.max)
                )

            if user.is_superuser or user.groups.filter(name='Super-Coordinator').exists():
                pass
            elif user.groups.filter(name='Coordinator').exists():
                queryset = queryset.filter(
                    complaint_type__complaint_subcategory__complaint_category__active_user=user
                )
            elif user.groups.filter(name='Initiator').exists():
                queryset = queryset.filter(submitted_by=user)
            else:
                queryset = Complaint.objects.none()

            total_complaints = queryset.count()

            by_company = list(
                queryset
                .annotate(
                    company_id=F('office_allocation__company_id'),
                    company_name=F('office_allocation__company__name'),
                )
                .values('company_id', 'company_name')
                .annotate(count=Count('id'))
                .order_by('-count')
            )

            by_company_and_status = list(
                queryset
                .annotate(
                    company_id=F('office_allocation__company_id'),
                    company_name=F('office_allocation__company__name'),
                )
                .values('company_id', 'company_name', 'status')
                .annotate(count=Count('id'))
                .order_by('company_name', '-count')
            )

            return Response({
                "period": {"start_date": start_date_str, "end_date": end_date_str},
                "total_complaints": total_complaints,
                "by_company": by_company,
                "by_company_and_status": by_company_and_status,
            })

        except Exception as e:
            logger.exception("Failed to generate company-wise report")
            return Response({"detail": f"Unexpected error occurred: {e}"}, status=500)


class RunEscalationView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        try:
            secret = request.headers.get('X-Escalation-Secret')
            if secret != settings.ESCALATION_SECRET:
                return Response(status=403)

            from io import StringIO
            from django.core.management import call_command

            output = StringIO()
            call_command('escalate_complaints', stdout=output)
        except Exception as e:
            return Response({"detail": f"Unexpected error occurred: {e}"}, status=500)

        return Response({"output": output.getvalue()})