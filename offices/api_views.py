from django.shortcuts import get_object_or_404
from django.db import IntegrityError
from django.db.models import OuterRef, Subquery

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
import logging

from config.storage import upload_base64_image, get_public_image_url
from users.permissions import HasModelPermission
from .models import Office, OfficeAllocation
from .serializers import OfficeListSerializer, OfficeAllocationListSerializer

logger = logging.getLogger(__name__)


# ---------- Office ----------

class OfficeList(APIView):
    permission_classes = [IsAuthenticated, HasModelPermission]
    required_permission = 'offices.view_office'

    def get(self, request):
        try:
            office_no = request.query_params.get('office_no')
            office_name = request.query_params.get('office_name')
            floor_no = request.query_params.get('floor_no')
            office_status = request.query_params.get('office_status')

            latest_allocation = OfficeAllocation.objects.filter(
                office=OuterRef('pk')
            ).order_by('-trs_time')

            offices = Office.objects.select_related('added_by').annotate(
                current_company_id=Subquery(latest_allocation.values('company')[:1]),
                current_company_displayname=Subquery(latest_allocation.values('company__name')[:1]),
            )

            if office_no:
                offices = offices.filter(office_no=office_no)
            if office_name:
                offices = offices.filter(office_name=office_name)
            if floor_no:
                offices = offices.filter(floor_no=floor_no)
            if office_status:
                offices = offices.filter(office_status=office_status)

            return Response(OfficeListSerializer(offices, many=True).data)
        except Exception as e:
            logger.exception("Failed to list offices")
            return Response({"detail": f"Unexpected error occurred: {e}"}, status=500)


class OfficeCreate(APIView):
    permission_classes = [IsAuthenticated, HasModelPermission]
    required_permission = 'offices.add_office'

    def post(self, request):
        serializer = OfficeListSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=400)

        try:
            office = serializer.save(added_by=request.user)
        except IntegrityError:
            return Response({"detail": "An office with this data already exists."}, status=400)
        except Exception as e:
            logger.exception("Failed to create office")
            return Response({"detail": f"Unexpected error occurred: {e}"}, status=500)

        return Response(OfficeListSerializer(office).data, status=201)


class OfficeUpdate(APIView):
    permission_classes = [IsAuthenticated, HasModelPermission]
    required_permission = 'offices.change_office'

    def patch(self, request, pk):
        try:
            latest_allocation = OfficeAllocation.objects.filter(
                office=OuterRef('pk')
            ).order_by('-trs_time')

            office = Office.objects.annotate(
                current_company_id=Subquery(latest_allocation.values('company')[:1]),
                current_company_displayname=Subquery(latest_allocation.values('company__name')[:1]),
            ).get(id=pk)
        except Office.DoesNotExist:
            return Response({"detail": "Office not found."}, status=404)

        serializer = OfficeListSerializer(office, data=request.data, partial=True)
        if not serializer.is_valid():
            return Response(serializer.errors, status=400)

        image_b64 = request.data.get('image_base64')
        image_url = office.image  # keep existing unless a new one is provided

        if image_b64:
            try:
                path = upload_base64_image(
                    image_b64, bucket="office-images", path_prefix=f"offices/{office.id}"
                )
                image_url = get_public_image_url("office-images", path)
            except Exception:
                logger.exception("Failed to upload office image for office %s", pk)
                return Response({"detail": "Image upload failed."}, status=400)

        try:
            serializer.save(image=image_url)
        except IntegrityError:
            return Response({"detail": "An office with this data already exists."}, status=400)
        except Exception:
            logger.exception("Failed to update office %s", pk)
            return Response({"detail": "Unexpected error occurred."}, status=500)

        return Response(serializer.data)


class OfficeDelete(APIView):
    permission_classes = [IsAuthenticated, HasModelPermission]
    required_permission = 'offices.delete_office'

    def delete(self, request, pk):
        try:
            office = get_object_or_404(Office, id=pk)
        except Exception:
            return Response({"detail": "Office not found."}, status=404)

        try:
            office.delete()
        except IntegrityError:
            return Response({"detail": "Cannot delete: office is referenced elsewhere."}, status=400)
        except Exception as e:
            logger.exception("Failed to delete office %s", pk)
            return Response({"detail": f"Unexpected error occurred: {e}"}, status=500)

        return Response(status=204)


class FloorList(APIView):
    permission_classes = [IsAuthenticated, HasModelPermission]
    required_permission = 'offices.view_office'

    def get(self, request):
        return Response([
            {"value": value, "label": label}
            for value, label in Office.FLOOR_CHOICES
        ])

# ---------- OfficeAllocation ----------

class OfficeAllocationList(APIView):
    permission_classes = [IsAuthenticated, HasModelPermission]
    required_permission = 'offices.view_officeallocation'

    def get(self, request):
        try:
            company = request.query_params.get('company')
            office = request.query_params.get('office')
            active = request.query_params.get('active')

            allocs = OfficeAllocation.objects.select_related('company', 'office', 'added_by')

            if company:
                allocs = allocs.filter(company=company)
            if office:
                allocs = allocs.filter(office=office)
            if active is not None:
                is_active = active.lower() == 'true'
                allocs = allocs.filter(end_date__isnull=is_active)

            return Response(OfficeAllocationListSerializer(allocs, many=True).data)
        except Exception as e:
            logger.exception("Failed to list office allocations")
            return Response({"detail": f"Unexpected error occurred: {e}"}, status=500)


class OfficeAllocationCreate(APIView):
    permission_classes = [IsAuthenticated, HasModelPermission]
    required_permission = 'offices.add_officeallocation'

    def post(self, request):
        serializer = OfficeAllocationListSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=400)

        try:
            allocation = serializer.save(added_by=request.user)
        except IntegrityError:
            return Response({"detail": "An allocation with this data already exists."}, status=400)
        except Exception as e:
            logger.exception("Failed to create office allocation")
            return Response({"detail": f"Unexpected error occurred: {e}"}, status=500)

        return Response(OfficeAllocationListSerializer(allocation).data, status=201)


class OfficeAllocationUpdate(APIView):
    permission_classes = [IsAuthenticated, HasModelPermission]
    required_permission = 'offices.change_officeallocation'

    def patch(self, request, pk):
        try:
            allocation = get_object_or_404(OfficeAllocation, id=pk)
        except Exception:
            return Response({"detail": "Office allocation not found."}, status=404)

        serializer = OfficeAllocationListSerializer(allocation, data=request.data, partial=True)
        if not serializer.is_valid():
            return Response(serializer.errors, status=400)

        try:
            serializer.save()
        except IntegrityError:
            return Response({"detail": "An allocation with this data already exists."}, status=400)
        except Exception as e:
            logger.exception("Failed to update office allocation %s", pk)
            return Response({"detail": f"Unexpected error occurred: {e}"}, status=500)

        return Response(serializer.data)


class OfficeAllocationDelete(APIView):
    permission_classes = [IsAuthenticated, HasModelPermission]
    required_permission = 'offices.delete_officeallocation'

    def delete(self, request, pk):
        try:
            allocation = get_object_or_404(OfficeAllocation, id=pk)
        except Exception:
            return Response({"detail": "Office allocation not found."}, status=404)

        try:
            allocation.delete()
        except IntegrityError:
            return Response({"detail": "Cannot delete: allocation is referenced elsewhere."}, status=400)
        except Exception as e:
            logger.exception("Failed to delete office allocation %s", pk)
            return Response({"detail": f"Unexpected error occurred: {e}"}, status=500)

        return Response(status=204)