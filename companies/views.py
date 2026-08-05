from django.shortcuts import render
from django.views.generic import UpdateView, DeleteView
from django.http import JsonResponse
from django.urls import reverse, reverse_lazy
from django_tables2 import SingleTableView
from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin
from django.contrib.auth.decorators import login_required, permission_required

from .models import Company
from .forms import CompanyForm
from .tables import CompanyTable

# Create your views here.
class CompaniesView(LoginRequiredMixin, PermissionRequiredMixin, SingleTableView):
    model = Company
    table_class = CompanyTable
    template_name = "shared/table_template.html"
    permission_required = 'companies.view_company'
    raise_exception = True

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        context["heading"] = "Companies"

        if self.request.user.has_perm('companies.add_company'):
            context['btn_modal'] = reverse('companies:create')
            context['btn_modal_title'] = 'Create Company'

        return context
   

class CompanyUpdateView(LoginRequiredMixin, PermissionRequiredMixin, UpdateView):
    model = Company
    form_class = CompanyForm
    template_name = "shared/partials/form_template.html"
    permission_required = 'companies.change_company'
    raise_exception = True

    def form_valid(self, form):
        form.save()
        return JsonResponse({ "success": True })

    def form_invalid(self, form):
        return render(self.request, self.template_name, { "form": form }, status=400)

  
class CompanyDeleteView(LoginRequiredMixin, PermissionRequiredMixin, DeleteView):
    model = Company
    template_name = "shared/partials/confirm_delete_template.html"
    permission_required = 'companies.delete_company'
    raise_exception = True
    success_url = reverse_lazy('companies:list')

    def delete(self, request, *args, **kwargs):
        self.get_object().delete()
        return JsonResponse({ "success": True })


@login_required
@permission_required('companies.add_company', raise_exception=True)
def create_company_view(request):
    form = CompanyForm(request.POST or None)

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

            result = form.save(commit=False)

            result.added_by = request.user

            result.save()

            return JsonResponse({ "success": True })
        
        except Exception:
            return form_error("Unexpected error occurred.")

    return render(
        request,
        'shared/partials/form_template.html',
        {
            'form': form,
            'form_title': 'Create Company'
        }
    )