from django.shortcuts import render, redirect
from django.views.generic import UpdateView, DeleteView
from django.urls import reverse, reverse_lazy
from django_tables2 import SingleTableView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.decorators import login_required

from .models import Company
from .forms import CompanyForm
from .tables import CompanyTable

# Create your views here.
class CompaniesView(LoginRequiredMixin, SingleTableView):
    model = Company
    table_class = CompanyTable
    template_name = "shared/table_template.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        context["heading"] = "Companies"
        context["create_url"] = reverse('companies:create')

        return context
    
class CompanyUpdateView(LoginRequiredMixin, UpdateView):
    model = Company
    form_class = CompanyForm
    template_name = "shared/form_template.html"
    success_url = reverse_lazy('companies:list')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        context["form_title"] = "Edit Company"

        return context
    
class CompanyDeleteView(LoginRequiredMixin, DeleteView):
    model = Company
    template_name = "shared/confirm_delete_template.html"
    success_url = reverse_lazy('companies:list')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        context["cancel_url"] = reverse_lazy('companies:list')

        return context

@login_required
def create_company_view(request):
    if request.method == 'POST':
        form = CompanyForm(request.POST)

        if form.is_valid():
            result = form.save(commit=False)

            result.added_by = request.user

            result.save()

            return redirect('companies:list')
        
    else:
        form = CompanyForm()

    return render(
        request,
        'shared/form_template.html',
        {
            'form': form,
            'form_title': 'Create Company'
        }
    )