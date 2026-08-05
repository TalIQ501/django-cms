import json

from django.shortcuts import render, redirect
from django.views.generic import UpdateView, DeleteView
from django.contrib.auth import logout
from django.contrib.auth.models import Group
from django.contrib.auth.decorators import login_required, permission_required
from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin
from django.contrib.auth.views import LoginView
from django.db import transaction, IntegrityError
from django.http import JsonResponse
from django.urls import reverse, reverse_lazy

from django_tables2 import SingleTableView

from .models import User
from .forms import UserCreateForm, UserUpdateForm, LoginForm
from .tables import UserTable

from companies.models import Company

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


class UserUpdateView(LoginRequiredMixin, PermissionRequiredMixin, UpdateView):
    model = User
    form_class = UserUpdateForm
    template_name = 'partials/user_form.html'
    permission_required = 'users.change_user'
    raise_exception = True

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        companies = Company.objects.all()
        roles_dict = dict(Group.objects.filter(name__in=['Initiator', 'Coordinator']).values_list('name', 'id'))
        initiator_role = roles_dict.get('Initiator')
        coordinator_role = roles_dict.get('Coordinator')

        company_actions = {
            str(initiator_role): [{'id': c.id, 'name': c.name} for c in companies]
        }

        context.update({
            'roles': Group.objects.exclude(name='System'),
            'initiator_id': initiator_role,
            'coordinator_id': coordinator_role,
            'company_options_json': json.dumps(company_actions),
        })
        return context

    def form_valid(self, form):
        form.save()
        return JsonResponse({ "success": True })
    
    def form_invalid(self, form):
        return JsonResponse({ 
            "success" : False,
            "errors": form.errors
        })


class UserDeleteView(LoginRequiredMixin, PermissionRequiredMixin, DeleteView):
    model = User
    template_name = 'shared/partials/confirm_delete_template.html'
    permission_required = 'complaints.delete_complaintcategory'
    raise_exception = True
    success_url = reverse_lazy('users:list')

    def delete(self, request, *args, **kwargs):
        self.get_object().delete()
        return JsonResponse({ "success": True })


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
    roles_dict = dict(Group.objects.filter(name__in=['Initiator', 'Coordinator']).values_list('name', 'id'))

    initiator_role = roles_dict['Initiator']
    coordinator_role = roles_dict['Coordinator']

    company_actions = {
        str(initiator_role): [{ 'id': c.id, 'name': c.name } for c in companies]
    }

    context = {
        'form': form,
        'initiator_id': initiator_role,
        'coordinator_id': coordinator_role,
        'roles': Group.objects.exclude(name='System'),
        'company_options_json': json.dumps(company_actions)
    }

    def form_error(message=None, status=400):
        if message:
            form.add_error(None, message)
        return JsonResponse({
            'success': False,
            'errors': form.errors,
        }, status=status)
    
    if request.method == 'POST':
        try:
            if not form.is_valid():
                return form_error()
            
            with transaction.atomic():
                user = form.save()
                
                active_category = form.cleaned_data.get('active_category')

                if active_category is not None:
                    active_category.active_user = user
                    active_category.save(update_fields=['active_user'])

            return JsonResponse({ 'success': True })
        except IntegrityError:
            return form_error('Could not link category to usder', status=400)

        except Exception:
            return form_error("Unexpected error occurred.", status=500)
        
    return render(
        request,
        "partials/user_form.html",
        context
    )
