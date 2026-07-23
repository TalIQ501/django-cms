# offices/views.py
from django.shortcuts import get_object_or_404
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
    OfficeSerializer, 
    OfficeTypeSerializer, 
    BuildingSerializer, 
    OfficeAllocationSerializer
)


class OfficeList(APIView):
    permission_classes = [IsAuthenticated]
    required_permission = 'offices.view_office'

    def get(self, request):
        office_no = request.get_params.get('office_no')
        floor_no = request.get_params.get('floor_no')
        office_status = request.get_params.get('office_status')
        office_type = request.get_params.get('office_type')
        building = request.get_params.get('building')

        offices = Office.objects.all()

        if office_no:
            offices = Office.objects.filter('office_no')
        if floor_no:
            offices = Office.objects.filter('floor_no')
        if office_status:
            offices = Office.objects.filter('office_status')
        if office_type:
            offices = Office.objects.filter('office_type')
        if building:
            offices = Office.objects.filter('building')
        
        
        return Response(OfficeSerializer(offices, many=True).data)


class OfficeCreate(APIView):
    permission_classes = [IsAuthenticated]
    required_permission = 'offices.add_office'

    def post(self, request):
        serializer = OfficeSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=400)

        try:
            office = serializer.save(added_by=request.user)
        except Exception:
            return Response({"detail": "Unexpected error occurred."}, status=500)

        return Response(OfficeSerializer(office).data, status=201)


class OfficeUpdate(APIView):
    permission_classes = [IsAuthenticated]
    required_permission = 'offices.change_office'

    def patch(self, request, pk):
        office = get_object_or_404(Office, id=pk)
        serializer = OfficeSerializer(office, data=request.data, partial=True)
        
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
        return Response(OfficeTypeSerializer(OfficeType.objects.all(), many=True).data)


class OfficeTypeCreate(APIView):
    permission_classes = [IsAuthenticated]
    required_permission = 'offices.add_officetype'

    def post(self, request):
        serializer = OfficeTypeSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=400)
        try:
            office_type = serializer.save(added_by=request.user)
        except Exception:
            return Response({"detail": "Unexpected error occurred."}, status=500)
        return Response(OfficeTypeSerializer(office_type).data, status=201)


class OfficeTypeUpdate(APIView):
    permission_classes = [IsAuthenticated]
    required_permission = 'offices.change_officetype'

    def patch(self, request, pk):
        office_type = get_object_or_404(OfficeType, id=pk)
        serializer = OfficeTypeSerializer(office_type, data=request.data, partial=True)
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
        return Response(BuildingSerializer(Building.objects.all(), many=True).data)


class BuildingCreate(APIView):
    permission_classes = [IsAuthenticated]
    required_permission = 'offices.add_building'

    def post(self, request):
        serializer = BuildingSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=400)
        try:
            building = serializer.save(added_by=request.user)
        except Exception:
            return Response({"detail": "Unexpected error occurred."}, status=500)
        return Response(BuildingSerializer(building).data, status=201)


class BuildingUpdate(APIView):
    permission_classes = [IsAuthenticated]
    required_permission = 'offices.change_building'

    def patch(self, request, pk):
        building = get_object_or_404(Building, id=pk)
        serializer = BuildingSerializer(building, data=request.data, partial=True)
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
        company = request.query_params.get('company')
        office = request.query_params.get('office')
        active = request.query_params.get('active')
        # start_date = request.query_paramas.get('start_date')
        # end_date = request.query_paramas.get('end_date')
        
        allocs = OfficeAllocation.objects.all()

        if company:
            allocs = OfficeAllocation.objects.filter(company=company)
        if office:
            allocs = OfficeAllocation.objects.filter(office=office)
        if active is not None:
            active = active == 'true'
            allocs = OfficeAllocation.objects.filter(end_date__is_null=active)

        return Response(OfficeAllocationSerializer(allocs, many=True).data)


class OfficeAllocationCreate(APIView):
    permission_classes = [IsAuthenticated]
    required_permission = 'offices.add_officeallocation'  # see note below — your original used add_office here

    def post(self, request):
        serializer = OfficeAllocationSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=400)
        try:
            allocation = serializer.save(added_by=request.user)
        except Exception:
            return Response({"detail": "Unexpected error occurred."}, status=500)
        return Response(OfficeAllocationSerializer(allocation).data, status=201)


class OfficeAllocationUpdate(APIView):
    permission_classes = [IsAuthenticated]
    required_permission = 'offices.change_officeallocation'

    def patch(self, request, pk):
        allocation = get_object_or_404(OfficeAllocation, id=pk)
        serializer = OfficeAllocationSerializer(allocation, data=request.data, partial=True)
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
    
