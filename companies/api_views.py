from django.shortcuts import get_object_or_404
from django.db import IntegrityError
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
import logging

from config.storage import upload_base64_image, get_public_image_url
from users.permissions import HasModelPermission
from .models import Company
from .serializers import CompanySerializer

logger = logging.getLogger(__name__)


class CompanyList(APIView):
    permission_classes = [IsAuthenticated, HasModelPermission]
    required_permission = 'companies.view_company'

    def get(self, request):
        try:
            companies = Company.objects.select_related('added_by')
            return Response(CompanySerializer(companies, many=True).data)
        except Exception as e:
            logger.exception("Failed to list companies")
            return Response({"detail": f"Unexpected error occurred: {e}"}, status=500)


class CompanyCreate(APIView):
    permission_classes = [IsAuthenticated, HasModelPermission]
    required_permission = 'companies.add_company'

    def post(self, request):
        serializer = CompanySerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=400)

        image_b64 = request.data.get('image_base64')
        image_url = None

        if image_b64:
            try:
                path = upload_base64_image(
                    image_b64, bucket="companies_bucket", path_prefix=f"companies/{request.user.id}"
                )
                image_url = get_public_image_url("companies_bucket", path)
            except Exception as e:
                logger.exception("Failed to upload company image")
                return Response({"detail": f"Image upload failed. {e}"}, status=500)

        try:
            company = serializer.save(added_by=request.user, image=image_url)
        except IntegrityError:
            return Response({"detail": "A company with this data already exists."}, status=409)
        except Exception as e:
            logger.exception("Failed to create company")
            return Response({"detail": f"Unexpected error occurred: {e}"}, status=500)

        return Response(CompanySerializer(company).data, status=201)


class CompanyUpdate(APIView):
    permission_classes = [IsAuthenticated, HasModelPermission]
    required_permission = 'companies.change_company'

    def patch(self, request, pk):
        try:
            company = get_object_or_404(Company, id=pk)
        except Exception:
            return Response({"detail": "Company not found."}, status=404)

        serializer = CompanySerializer(company, data=request.data, partial=True)
        if not serializer.is_valid():
            return Response(serializer.errors, status=400)

        image_b64 = request.data.get('image_base64')
        image_url = company.image

        if image_b64:
            try:
                path = upload_base64_image(
                    image_b64, bucket="companies_bucket", path_prefix=f"companies/{company.id}"
                )
                image_url = get_public_image_url("companies_bucket", path)
            except Exception as e:
                logger.exception("Failed to upload company image")
                return Response({"detail": f"Image upload failed. : {e}"}, status=500)

        try:
            serializer.save(image=image_url)
        except IntegrityError:
            return Response({"detail": "A company with this data already exists."}, status=409)
        except Exception:
            logger.exception("Failed to update company %s", pk)
            return Response({"detail": "Unexpected error occurred."}, status=500)

        return Response(serializer.data)


class CompanyDelete(APIView):
    permission_classes = [IsAuthenticated, HasModelPermission]
    required_permission = 'companies.delete_company'

    def delete(self, request, pk):
        try:
            company = get_object_or_404(Company, id=pk)
        except Exception:
            return Response({"detail": "Company not found."}, status=404)

        try:
            company.delete()
        except IntegrityError:
            return Response({"detail": "Cannot delete: company is referenced elsewhere."}, status=409)
        except Exception as e:
            logger.exception("Failed to delete company %s", pk)
            return Response({"detail": f"Unexpected error occurred: {e}"}, status=500)

        return Response(status=204)