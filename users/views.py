import json

from django.shortcuts import render, redirect

from django.contrib.auth import login, logout
from django.contrib.auth.models import Group
from django.contrib.auth.decorators import login_required, permission_required
from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin
from django.contrib.auth.views import LoginView
from django.utils.safestring import mark_safe
from django.http import JsonResponse
from django.urls import reverse

from django_tables2 import SingleTableView

from .models import User
from .forms import UserCreateForm, LoginForm
from .tables import UserTable

from companies.models import Company
from complaints.models import ComplaintCategory

class CustomLoginView(LoginView):
    template_name = "users/login.html"
    authentication_form = LoginForm

class UserView(LoginRequiredMixin, PermissionRequiredMixin, SingleTableView):
    model = User
    table_class = UserTable
    template_name = "shared/table_template.html"
    permission_required = 'users.view_user'
    raise_exception = True

    def get_context_data(self, **kwargs):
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

def logout_view(request):
    if request.method == 'POST':
        logout(request)
        return redirect('users:login')
    return redirect('users:dashboard')

@login_required
@permission_required('users.add_user', raise_exception=True)
def create_user_view(request):
    companies = Company.objects.all()
    form = UserCreateForm(request.POST or None)
    initiator_role = Group.objects.get(name='Initiator')

    company_actions = {
        str(initiator_role.id): [{ 'id': c.id, 'name': c.name } for c in companies]
    }

    context = {
        'form': form,
        'initiator_id': initiator_role.id,
        'roles': Group.objects.exclude(name='System'),
        'company_options_json': json.dumps(company_actions)
    }

    def form_error(message=None):
        if message:
            form.add_error(None, message)
        return render(
            request, 
            "partials/user_form.html",
            context
        )
    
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
        "partials/user_form.html",
        context
    )
