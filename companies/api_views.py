# companies/views.py
from django.shortcuts import get_object_or_404
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated

from .models import Company
from .serializers import CompanySerializer


class CompanyList(APIView):
    permission_classes = [IsAuthenticated]
    required_permission = 'companies.view_company'

    def get(self, request):
        companies = Company.objects.all()
        return Response(CompanySerializer(companies, many=True).data)


class CompanyCreate(APIView):
    permission_classes = [IsAuthenticated]
    required_permission = 'companies.add_company'

    def post(self, request):
        serializer = CompanySerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=400)

        try:
            company = serializer.save(added_by=request.user)
        except Exception:
            return Response({"detail": "Unexpected error occurred."}, status=500)

        return Response(CompanySerializer(company).data, status=201)


class CompanyUpdate(APIView):
    permission_classes = [IsAuthenticated]
    required_permission = 'companies.change_company'

    def patch(self, request, pk):
        company = get_object_or_404(Company, id=pk)
        serializer = CompanySerializer(company, data=request.data, partial=True)
        if not serializer.is_valid():
            return Response(serializer.errors, status=400)
        serializer.save()
        return Response(serializer.data)


class CompanyDelete(APIView):
    permission_classes = [IsAuthenticated]
    required_permission = 'companies.delete_company'

    def delete(self, request, pk):
        company = get_object_or_404(Company, id=pk)
        company.delete()
        return Response(status=204)