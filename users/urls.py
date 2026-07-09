from django.urls import path
from .views import (
    logout_view, 
    dashboard_view,
    create_user_view,
    UserView,
    CustomLoginView
)

app_name= "users"

urlpatterns = [
    path('', UserView.as_view(), name='list'),
    path(
        'login/', 
        CustomLoginView.as_view(),
        name='login'
    ),
    path('logout/', logout_view, name='logout'),
    path('create/', create_user_view, name='create'),
    path('dashboard/', dashboard_view, name='dashboard'),

]
