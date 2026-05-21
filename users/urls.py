from django.urls import path
from django.contrib.auth.views import LoginView
from .views import logout_view, dashboard_view
from .forms import LoginForm

app_name= "users"

urlpatterns = [
    path(
        'login/', 
        LoginView.as_view(
            authentication_form=LoginForm,
            template_name='users/login.html',
            redirect_authenticated_user=True
        ),
        name='login'
    ),
    path('logout/', logout_view, name='logout'),
    path('dashboard/', dashboard_view, name='dashboard')
]
