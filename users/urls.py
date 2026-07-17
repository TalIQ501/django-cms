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

app_name= "users"

urlpatterns = [
    path('', UserView.as_view(), name='list'),
    path('create/', create_user_view, name='create'),
    path('<int:pk>/edit', UserUpdateView.as_view(), name='edit'),
    path('<int:pk>/delete', UserDeleteView.as_view(), name='delete'),
    
    path('login/', CustomLoginView.as_view(), name='login'),

    path('logout/', logout_view, name='logout'),
    path('dashboard/', dashboard_view, name='dashboard'),
]
