from django.shortcuts import render, redirect
from django.views.generic import UpdateView, DeleteView
from django.urls import reverse, reverse_lazy
from django_tables2 import SingleTableView

from .models import Office, OfficeType, Building
from .forms import OfficeTypeForm, BuildingForm, OfficeForm
from .tables import OfficeTable, OfficeTypeTable, BuildingTable


# Create your views here.
class OfficesView(SingleTableView):
    model = Office
    table_class = OfficeTable
    template_name = "shared/table_template.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        context["heading"] = "Offices"
        context["create_url"] = reverse('offices:create')

        return context
    
class OfficeUpdateView(UpdateView):
    model = Office
    form_class = OfficeForm
    template_name = 'shared/form_template.html'
    success_url = reverse_lazy('offices:offices-list')

class OfficeDeleteView(DeleteView):
    model = Office
    template_name = "shared/confirm_delete_template.html"
    success_url = reverse_lazy("offices:offices-list")

class OfficeTypesView(SingleTableView):
    model = OfficeType
    table_class = OfficeTypeTable
    template_name = "shared/table_template.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        context["heading"] = "Office Types"
        context["create_url"] = reverse('offices:types-create')

        return context
    
class OfficeTypeUpdateView(UpdateView):
    model = OfficeType
    form_class = OfficeTypeForm
    template_name = 'shared/form_template.html'
    success_url = reverse_lazy('offices:types-list')

class OfficeTypeDeleteView(DeleteView):
    model = OfficeType
    template_name = "shared/confirm_delete_template.html"
    success_url = reverse_lazy("offices:types-list")
    
class BuildingsView(SingleTableView):
    model = Building
    table_class = BuildingTable
    template_name = "shared/table_template.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        context["heading"] = "Buildings"
        context["create_url"] = reverse('offices:buildings-create')

        return context
    
class BuildingUpdateView(UpdateView):
    model = Building
    form_class = BuildingForm
    template_name = "shared/form_template.html"
    success_url = reverse_lazy("offices:buildings-list")

class BuildingDeleteView(DeleteView):
    model = Building
    template_name = "shared/confirm_delete_template.html"
    success_url = reverse_lazy("offices:buildings-list")


def create_office_type_view(request):
    if request.method == 'POST':
        form = OfficeTypeForm(request.POST)
        
        if form.is_valid():
            result = form.save()

            result.added_by = request.user

            result.save()

            return redirect('offices:types-list')
        
    else:
        form = OfficeTypeForm()

    return render(
        request, 
        'shared/form_template.html',
        {
            'form': form,
            'form_title': 'Create Office Type'
        }
    )

def create_buildings_view(request):
    if request.method == 'POST':
        form = BuildingForm(request.POST)

        if form.is_valid():
            result = form.save(commit=False)

            result.added_by = request.user

            result.save()

            return redirect('offices:buildings')
        
    else:
        form = BuildingForm()

    return render(
        request, 
        'shared/form_template.html',
        {
            'form': form,
            'form_title': 'Create Building',
        }
    )

def create_office_view(request):
    if request.method == 'POST':
        form = OfficeForm(request.POST)

        if form.is_valid():
            result = form.save()

            result.added_by = request.user

            result.save()

            return redirect('offices:list')
        
    else:
        form = OfficeForm()

    return render(
        request, 
        'shared/form_template.html',
        {
            'form': form,
            'form_title': 'Create Offices',
        }
    )

