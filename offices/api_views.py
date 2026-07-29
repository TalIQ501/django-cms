from django.shortcuts import get_object_or_404
from django.db.models import OuterRef, Subquery

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated

from .models import (
    Office, 
    OfficeAllocation
)
from .serializers import (
    OfficeListSerializer, 
    OfficeAllocationListSerializer
)


class OfficeList(APIView):
    permission_classes = [IsAuthenticated]
    required_permission = 'offices.view_office'

    def get(self, request):
        try:
            office_no = request.query_params.get('office_no')
            office_name = request.query_params.get('office_name')
            floor_no = request.query_params.get('floor_no')
            office_status = request.query_params.get('office_status')

            offices = Office.objects.all()

            latest_allocation = OfficeAllocation.objects.filter(
                office=OuterRef('pk')
            ).order_by('-trs_time')

            offices = Office.objects.annotate(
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

        except Exception as e:
            return Response({"error": f'Unexpected error occured: {e}'}, status=500)
      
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
        except Exception as e:
            return Response({"error": f'Unexpected error occured: {e}'}, status=500)

        return Response(OfficeListSerializer(office).data, status=201)


class OfficeUpdate(APIView):
    permission_classes = [IsAuthenticated]
    required_permission = 'offices.change_office'

    def patch(self, request, pk):
        office = get_object_or_404(Office, id=pk)
        serializer = OfficeListSerializer(office, data=request.data, partial=True)
        
        if not serializer.is_valid():
            return Response(serializer.errors, status=400)

        try:
            serializer.save()
        except Exception as e:
            return Response({"error": f'Unexpected error occured: {e}'}, status=500)
        return Response(serializer.data)


class OfficeDelete(APIView):
    permission_classes = [IsAuthenticated]
    required_permission = 'offices.delete_office'

    def delete(self, request, pk):
        office = get_object_or_404(Office, id=pk)
        try:
            office.delete()
        except Exception as e:
            return Response({"error": f'Unexpected error occured: {e}'}, status=500)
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

        try:
            serializer.save()
        except Exception as e:
            return Response({"error": f'Unexpected error occured: {e}'}, status=500)
        
        return Response(serializer.data)


class OfficeAllocationDelete(APIView):
    permission_classes = [IsAuthenticated]
    required_permission = 'offices.delete_officeallocation'

    def delete(self, request, pk):
        allocation = get_object_or_404(OfficeAllocation, id=pk)

        try:
            allocation.delete()
        except Exception as e:
            return Response({"error": f'Unexpected error occured: {e}'}, status=500)

        return Response(status=204)
    
