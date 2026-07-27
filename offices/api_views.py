from django.shortcuts import get_object_or_404
from django.db.models import OuterRef, Subquery

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated

from .models import (
    Office, 
    OfficeType, 
    Building, 
    OfficeAllocation
)
from .serializers import (
    OfficeListSerializer, 
    OfficeTypeListSerializer, 
    BuildingListSerializer, 
    OfficeAllocationListSerializer
)


class OfficeList(APIView):
    permission_classes = [IsAuthenticated]
    required_permission = 'offices.view_office'

    def get(self, request):
        office_no = request.query_params.get('office_no')
        office_name = request.query_params.get('office_name')
        floor_no = request.query_params.get('floor_no')
        office_status = request.query_params.get('office_status')
        office_type = request.query_params.get('office_type')
        building = request.query_params.get('building')

        offices = Office.objects.all()

        latest_allocation = OfficeAllocation.objects.filter(
            office=OuterRef('pk')
        ).order_by('-trs_time')

        offices = Office.objects.annotate(
            current_company_id=Subquery(latest_allocation.values('company')[:1]),
            current_company_displayname=Subquery(latest_allocation.values('company__name')[:1]),
        )

        if office_no:
            offices = Office.objects.filter(office_no=office_no)
        if office_name:
            offices = Office.objects.filter(office_name=office_name)
        if floor_no:
            offices = Office.objects.filter(floor_no=floor_no)
        if office_status:
            offices = Office.objects.filter(office_status=office_status)
        if office_type:
            offices = Office.objects.filter(office_type=office_type)
        if building:
            offices = Office.objects.filter(building=building)
        
        
        return Response(OfficeListSerializer(offices, many=True).data)


class OfficeCreate(APIView):
    permission_classes = [IsAuthenticated]
    required_permission = 'offices.add_office'

    def post(self, request):
        serializer = OfficeListSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=400)

        try:
            office = serializer.save(added_by=request.user)
        except Exception:
            return Response({"detail": "Unexpected error occurred."}, status=500)

        return Response(OfficeListSerializer(office).data, status=201)


class OfficeUpdate(APIView):
    permission_classes = [IsAuthenticated]
    required_permission = 'offices.change_office'

    def patch(self, request, pk):
        office = get_object_or_404(Office, id=pk)
        serializer = OfficeListSerializer(office, data=request.data, partial=True)
        
        if not serializer.is_valid():
            return Response(serializer.errors, status=400)
        
        serializer.save()
        return Response(serializer.data)


class OfficeDelete(APIView):
    permission_classes = [IsAuthenticated]
    required_permission = 'offices.delete_office'

    def delete(self, request, pk):
        office = get_object_or_404(Office, id=pk)
        office.delete()
        return Response(status=204)
    
class OfficeTypeList(APIView):
    permission_classes = [IsAuthenticated]
    required_permission = 'offices.view_officetype'

    def get(self, request):
        return Response(OfficeTypeListSerializer(OfficeType.objects.all(), many=True).data)


class OfficeTypeCreate(APIView):
    permission_classes = [IsAuthenticated]
    required_permission = 'offices.add_officetype'

    def post(self, request):
        serializer = OfficeTypeListSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=400)
        try:
            office_type = serializer.save(added_by=request.user)
        except Exception:
            return Response({"detail": "Unexpected error occurred."}, status=500)
        return Response(OfficeTypeListSerializer(office_type).data, status=201)


class OfficeTypeUpdate(APIView):
    permission_classes = [IsAuthenticated]
    required_permission = 'offices.change_officetype'

    def patch(self, request, pk):
        office_type = get_object_or_404(OfficeType, id=pk)
        serializer = OfficeTypeListSerializer(office_type, data=request.data, partial=True)
        if not serializer.is_valid():
            return Response(serializer.errors, status=400)
        serializer.save()
        return Response(serializer.data)


class OfficeTypeDelete(APIView):
    permission_classes = [IsAuthenticated]
    required_permission = 'offices.delete_officetype'

    def delete(self, request, pk):
        office_type = get_object_or_404(OfficeType, id=pk)
        office_type.delete()
        return Response(status=204)


class BuildingList(APIView):
    permission_classes = [IsAuthenticated]
    required_permission = 'offices.view_building'

    def get(self, request):
        return Response(BuildingListSerializer(Building.objects.all(), many=True).data)


class BuildingCreate(APIView):
    permission_classes = [IsAuthenticated]
    required_permission = 'offices.add_building'

    def post(self, request):
        serializer = BuildingListSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=400)
        try:
            building = serializer.save(added_by=request.user)
        except Exception:
            return Response({"detail": "Unexpected error occurred."}, status=500)
        return Response(BuildingListSerializer(building).data, status=201)


class BuildingUpdate(APIView):
    permission_classes = [IsAuthenticated]
    required_permission = 'offices.change_building'

    def patch(self, request, pk):
        building = get_object_or_404(Building, id=pk)
        serializer = BuildingListSerializer(building, data=request.data, partial=True)
        if not serializer.is_valid():
            return Response(serializer.errors, status=400)
        serializer.save()
        return Response(serializer.data)


class BuildingDelete(APIView):
    permission_classes = [IsAuthenticated]
    required_permission = 'offices.delete_building'

    def delete(self, request, pk):
        building = get_object_or_404(Building, id=pk)
        building.delete()
        return Response(status=204)


class OfficeAllocationList(APIView):
    permission_classes = [IsAuthenticated]
    required_permission = 'offices.view_officeallocation'

    def get(self, request):
        try:
            company = request.query_params.get('company')
            office = request.query_params.get('office')
            active = request.query_params.get('active')
            # start_date = request.query_paramas.get('start_date')
            # end_date = request.query_paramas.get('end_date')
            
            allocs = OfficeAllocation.objects.all()

            if company:
                allocs = allocs.objects.filter(company=company)
            if office:
                allocs = allocs.objects.filter(office=office)
            if active is not None:
                active = active == 'true'
                allocs = allocs.objects.filter(end_date__isnull=active)

            return Response(OfficeAllocationListSerializer(allocs, many=True).data)
        except Exception as e:
            return Response({"detail": f"Unexpected error occurred: {e}"}, status=500)


class OfficeAllocationCreate(APIView):
    permission_classes = [IsAuthenticated]
    required_permission = 'offices.add_officeallocation'

    def post(self, request):
        serializer = OfficeAllocationListSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=400)
        try:
            allocation = serializer.save(added_by=request.user)
        except Exception:
            return Response({"detail": "Unexpected error occurred."}, status=500)
        return Response(OfficeAllocationListSerializer(allocation).data, status=201)


class OfficeAllocationUpdate(APIView):
    permission_classes = [IsAuthenticated]
    required_permission = 'offices.change_officeallocation'

    def patch(self, request, pk):
        allocation = get_object_or_404(OfficeAllocation, id=pk)
        serializer = OfficeAllocationListSerializer(allocation, data=request.data, partial=True)
        if not serializer.is_valid():
            return Response(serializer.errors, status=400)
        serializer.save()
        return Response(serializer.data)


class OfficeAllocationDelete(APIView):
    permission_classes = [IsAuthenticated]
    required_permission = 'offices.delete_officeallocation'

    def delete(self, request, pk):
        allocation = get_object_or_404(OfficeAllocation, id=pk)
        allocation.delete()
        return Response(status=204)
    
