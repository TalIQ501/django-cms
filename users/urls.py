from django.urls import path
from .views import logout_view, dashboard_view, CustomLoginView

app_name= "users"

urlpatterns = [
    path(
        'login/', 
        CustomLoginView.as_view(),
        name='login'
    ),
    path('logout/', logout_view, name='logout'),
    path('dashboard/', dashboard_view, name='dashboard')
]
