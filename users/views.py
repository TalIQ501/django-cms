from django.shortcuts import render, redirect

from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin
from django.contrib.auth.views import LoginView
from django.http import JsonResponse
from django.urls import reverse
from django_tables2 import SingleTableView

from .models import User
from .forms import UserCreateForm, LoginForm
from .tables import UserTable

class CustomLoginView(LoginView):
    template_name = "users/login.html"
    authentication_form = LoginForm

class UserView(LoginRequiredMixin, PermissionRequiredMixin, SingleTableView):
    model = User
    table_class = UserTable
    template_name = "shared/table_template.html"
    permission_required = 'users.view_user'
    raise_exception = True

    def context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        context['heading'] = 'Users'

        if self.request.user.has_perm('users.add_user'):
            context['btn_modal'] = reverse('users:create')
            context['btn_modal_title'] = 'Create User'

        return context


@login_required
def dashboard_view(request):
    
    return render(
        request,
        'users/dashboard.html',
        {
            'user': request.user
        }
    )


def create_user_view(request):
    form = UserCreateForm(request.POST or None)

    def form_error(message=None):
        if message:
            form.add_error(None, message)
        return render(request, "shared/partials/form_template.html", {
            "form": form,
        })
    
    if request.method == 'POST':
        try:
            if not form.is_valid():
                return form_error()
            
            form.save()

            return JsonResponse({ 'success': True })

        except Exception:
            return form_error("Unexpected error occurred.")
        
    return render(
        request,
        'shared/partials/form_template.html',
        {
            'form': form,
            'form_title': 'Create User'
        }
    )

def logout_view(request):
    if request.method == 'POST':
        logout(request)
        return redirect('users:login')
    return redirect('users:dashboard')