from django.shortcuts import get_object_or_404
from django.db import transaction, IntegrityError
from django.contrib.auth import authenticate, update_session_auth_hash
from django.contrib.auth.models import Group
import logging

from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.response import Response
from rest_framework_simplejwt.views import TokenObtainPairView
from rest_framework_simplejwt.tokens import RefreshToken

from users.permissions import HasModelPermission
from .serializers import (
    ApiTokenObtainPairSerializer,
    UserTypeSerializer,
    UserListSerializer,
    UserCreateSerializer,
    UserUpdateSerializer,
    ChangePasswordRequestSerializer
)
from complaints.models import ComplaintCategory
from .models import User

logger = logging.getLogger(__name__)


class ApiTokenObtainPairView(TokenObtainPairView):
    serializer_class = ApiTokenObtainPairSerializer


class IdentityView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        try:
            group = request.user.groups.first()
            return Response({
                'username': request.user.username,
                'role': group.name if group else None,
                'id': request.user.id,
            })
        except Exception:
            logger.exception("Failed to fetch identity for user %s", request.user.id)
            return Response({"detail": "Unexpected error occurred."}, status=500)


class LogoutView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        try:
            refresh_token = request.data['refresh']
            token = RefreshToken(refresh_token)
            token.blacklist()
            return Response(status=204)
        except KeyError:
            return Response({"detail": "Refresh token is required."}, status=400)
        except Exception:
            return Response({"detail": "Invalid or expired refresh token."}, status=401)


class UserTypeList(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        try:
            groups = Group.objects.exclude(name='System')
            return Response(UserTypeSerializer(groups, many=True).data)
        except Exception as e:
            logger.exception('Failed to retrieve groups')
            return Response({"detail": f"Unexpected error occurred: {e}"}, status=500)


class UserList(APIView):
    permission_classes = [IsAuthenticated, HasModelPermission]
    required_permission = 'users.view_user'

    def get(self, request):
        try:
            users = User.objects.select_related(
                'initiator_company', 'office_allocation'
            ).prefetch_related(
                'groups', 'complaint_category_active_user'
            ).all()
            return Response(UserListSerializer(users, many=True).data)
        except Exception as e:
            logger.exception("Failed to list users")
            return Response({"detail": f"Unexpected error occurred: {e}"}, status=500)


class UserCreate(APIView):
    permission_classes = [IsAuthenticated, HasModelPermission]
    required_permission = 'users.add_user'

    def post(self, request):
        serializer = UserCreateSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=400)

        category_id = request.data.get('active_category')

        try:
            with transaction.atomic():
                user = serializer.save()

                if category_id:
                    try:
                        category = ComplaintCategory.objects.get(id=category_id)
                    except ComplaintCategory.DoesNotExist:
                        raise ValueError("Invalid category")
                    category.active_user = user
                    category.save(update_fields=['active_user'])

        except IntegrityError:
            return Response({"detail": "Could not link category to user."}, status=409)
        except ValueError:
            return Response({"detail": "Invalid active category selected."}, status=400)
        except Exception as e:
            logger.exception("Failed to create user")
            return Response({"detail": f"Unexpected error occurred: {e}"}, status=500)

        return Response(UserListSerializer(user).data, status=201)


class UserUpdate(APIView):
    permission_classes = [IsAuthenticated, HasModelPermission]
    required_permission = 'users.change_user'

    def patch(self, request, user_id):
        try:
            user = get_object_or_404(User, id=user_id)

            serializer = UserUpdateSerializer(user, data=request.data, partial=True)
            if not serializer.is_valid():
                return Response(serializer.errors, status=409)

            serializer.save()
        except IntegrityError:
            return Response({"detail": "A user with this data already exists."}, status=409)
        except Exception as e:
            logger.exception("Failed to update user %s", user_id)
            return Response({"detail": f"Unexpected error occurred: {e}"}, status=500)

        return Response(serializer.data)


class UserDelete(APIView):
    permission_classes = [IsAuthenticated, HasModelPermission]
    required_permission = 'users.delete_user'

    def delete(self, request, user_id):
        try:
            user = get_object_or_404(User, id=user_id)
        except Exception:
            return Response({"detail": "User not found."}, status=404)

        try:
            user.delete()
        except IntegrityError:
            return Response({"detail": "Cannot delete: user is referenced elsewhere."}, status=409)
        except Exception as e:
            logger.exception("Failed to delete user %s", user_id)
            return Response({"detail": f"Unexpected error occurred: {e}"}, status=500)

        return Response(status=204)


class SimpleLogin(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        username = (request.data.get('username') or '').strip().lower()
        password = (request.data.get('password') or '').strip()

        if not username or not password:
            return Response({"detail": "Username and password are required."}, status=400)

        try:
            user = authenticate(username=username, password=password)

            if user is None:
                return Response({"detail": "Invalid credentials."}, status=401)

            if user.status != 'active':
                return Response({"detail": "Account is inactive."}, status=403)
            elif user.initiator_company and user.initiator_company.status != 'active':
                return Response({"detail": "Company is inactive."}, status=403)

            return Response(UserListSerializer(user).data)
        except Exception as e:
            logger.exception("Failed during simple login for username %s", username)
            return Response({"detail": f"Unexpected error occurred: {e}"}, status=500)


class ChangePasswordRequest(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = ChangePasswordRequestSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=400)

        user = request.user
        current_password = serializer.validated_data['current_password']
        new_password = serializer.validated_data['new_password']

        if not user.check_password(current_password):
            return Response({"detail": "Current password is incorrect."}, status=400)

        try:
            user.set_password(new_password)
            user.save(update_fields=['password'])
        except Exception:
            logger.exception("Failed to change password for user %s", user.id)
            return Response({"detail": "Unexpected error occurred."}, status=500)

        return Response({"detail": "Password changed successfully."}, status=200)