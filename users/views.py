from django.shortcuts import render, redirect

from django.contrib.auth import authenticate, login
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect

from .models import User


def login_view(request):
    if request.method == 'POST':
        username = request.POST.get("username")
        password = request.POST.get("password")

        user = authenticate(
            request,
            username = username,
            password = password,
        )

        if user is not None:
            login(request, user)
            redirect('/profile/')

        return render(
            request,
            'users/login.html',
            { "error": "Invalid username or password" }
        )
    
    return render(
        request,
        'users/login.html'
    ) 


@login_required
def profile_view(request):
    
    return render(
        request,
        'users/profile.html',
        {
            'user': request.user
        }
    )


def register_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        if User.objects.filter(username=username).exists():
            return render(
                request,
                "users/register.html",
                {
                    'error': 'Username already taken'
                }
            )
        
        user = User.objects.create_user(
            username = username,
            password = password,
        )

        login(request, user)

        return redirect('profile')
    
    return render(
        request,
        'users/register.html'
    )

