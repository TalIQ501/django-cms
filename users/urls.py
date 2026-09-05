from django.urls import path
from .views import (
    logout_view, 
    dashboard_view,
    create_user_view,
    UserView,
    UserUpdateView,
    UserDeleteView,
    CustomLoginView,
)

from rest_framework_simplejwt.views import TokenRefreshView

from .api_views import (
    ApiTokenObtainPairView, 
    IdentityView, 
    LogoutView,
    UserTypeList,
    UserList,
    UserCreate,
    UserUpdate,
    UserDelete,
    SimpleLogin,
    ChangePasswordRequest
)


app_name= "users"

urlpatterns = [
    path('', UserView.as_view(), name='list'),
    path('create/', create_user_view, name='create'),
    path('<int:pk>/edit', UserUpdateView.as_view(), name='edit'),
    path('<int:pk>/delete', UserDeleteView.as_view(), name='delete'),
    
    path('login/', CustomLoginView.as_view(), name='login'),

    path('logout/', logout_view, name='logout'),
    path('dashboard/', dashboard_view, name='dashboard'),

    path('api/token', ApiTokenObtainPairView.as_view(), name='api-token'),
    path('api/token/refresh', TokenRefreshView.as_view(), name='api-token-refresh'),
    path('api/identity', IdentityView.as_view(), name='api-identity'),
    path('api/logout', LogoutView.as_view(), name='api-login'),

    path('api/user-types/', UserTypeList.as_view()),

    path('api/users/', UserList.as_view()),
    path('api/users/create/', UserCreate.as_view()),
    path('api/users/<int:user_id>/edit/', UserUpdate.as_view()),
    path('api/users/<int:user_id>/delete/', UserDelete.as_view()),

    path('api/simple-login', SimpleLogin.as_view(), name='api-simple-login'),
    path('api/change-pwd-request', ChangePasswordRequest.as_view(), name='api-change-pwd-request'),
]
