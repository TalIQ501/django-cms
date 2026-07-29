from django.shortcuts import get_object_or_404
from django.db import transaction, IntegrityError
from django.contrib.auth import authenticate

from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.response import Response
from rest_framework_simplejwt.views import TokenObtainPairView
from rest_framework_simplejwt.tokens import RefreshToken

from .serializers import (
    ApiTokenObtainPairSerializer, 
    UserListSerializer, 
    UserCreateSerializer,
    UserUpdateSerializer                      
)

from complaints.models import ComplaintCategory

from .models import User


class ApiTokenObtainPairView(TokenObtainPairView):
    serializer_class = ApiTokenObtainPairSerializer

class IdentityView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        group = request.user.groups.first()
        return Response({
            'username': request.user.username,
            'role': group.name if group else None,
            'id': request.user.id,
        })


class LogoutView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        try:
            refresh_token = request.data['refresh']
            token = RefreshToken(refresh_token)
            token.blacklist()
            return Response(status=206)
        except Exception:
            return Response(status=400)


class UserList(APIView):
    permission_classes = [IsAuthenticated]
    required_permission = 'users.view_user'

    def get(self, request):
        try:
            users = User.objects.all()
            serializer = UserListSerializer(users, many=True)
            return Response(serializer.data)
        except Exception as e:
            return Response({ "error": f'Unexpected error occurred: {e}' }, status=500)


class UserCreate(APIView):
    permission_classes = [IsAuthenticated]
    required_permission = 'users.add_user'

    def post(self, request):
        serializer = UserCreateSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=400)

        category_id = request.data.get('active_category')

        try:
            with transaction.atomic():
                user = serializer.save()

                if category_id is not None:
                    try:
                        category = ComplaintCategory.objects.get(id=category_id)
                    except ComplaintCategory.DoesNotExist:
                        raise ValueError("Invalid category")
                    category.active_user = user
                    category.save(update_fields=['active_user'])

        except IntegrityError:
            return Response({"detail": "Could not link category to user"}, status=400)
        except ValueError:
            return Response({"detail": "Invalid active category selected."}, status=400)
        except Exception as e:
            return Response({"error": f'Unexpected error occured: {e}'}, status=500)

        return Response(UserListSerializer(user).data, status=201)


class UserUpdate(APIView):
    permission_classes = [IsAuthenticated]
    required_permission = 'users.change_user'

    def patch(self, request, user_id):
        user = get_object_or_404(User, id=user_id)
        serializer = UserUpdateSerializer(user, data=request.data, partial=True)

        if not serializer.is_valid():
            return Response(serializer.errors, status=400)

        try:
            serializer.save()
        except Exception as e:
            return Response({ 'error': f'Unexpected error occured: { e }'}, status=500)
        return Response(serializer.data)


class UserDelete(APIView):
    permission_classes = [IsAuthenticated]
    required_permission = 'complaints.delete_complaintcategory'

    def delete(self, request, user_id):
        user = get_object_or_404(User, id=user_id)

        try:
            user.delete()
        except Exception as e:
            return Response({ 'error': f'Unexpected error occurred: { e }' }, status=500)
        return Response({ 'detail': f'User { user.username } deleted successfully' }, status=204)


class SimpleLoginView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        username = request.data.get('username')
        password = request.data.get('password')

        if not username or not password:
            return Response({"detail": "Username and password are required."}, status=400)

        user = authenticate(username=username, password=password)

        if user is None:
            return Response({"detail": "Invalid credentials."}, status=401)

        if not user.is_active:
            return Response({"detail": "Account is inactive."}, status=403)

        group = user.groups.first()
        active_category = user.complaint_category_active_user.first()

        return Response(UserListSerializer(user).data)