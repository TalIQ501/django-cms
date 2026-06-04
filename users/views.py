from django.shortcuts import render, redirect

from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView

from .forms import RegisterForm, LoginForm

class CustomLoginView(LoginView):
    template_name = "users/login.html"
    authentication_form = LoginForm

@login_required
def dashboard_view(request):
    
    return render(
        request,
        'users/dashboard.html',
        {
            'user': request.user
        }
    )


def register_view(request):
    if request.method == 'POST':
        form = RegisterForm(
            request.POST,
            request.FILES
        )

        if form.is_valid():
            user = form.save()

            login(request, user)

            return("users:dashboard")
        
    else:
        form = RegisterForm()
    
    return render(
        request,
        'users/register.html',
        {
            'form': form
        }
    )

def logout_view(request):
    if request.method == 'POST':
        logout(request)
        return redirect('users:login')
    return redirect('users:dashboard')