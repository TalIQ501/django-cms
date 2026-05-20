from typing import Any

from django.shortcuts import render, redirect
from django.views.generic import UpdateView, DeleteView
from django.urls import reverse_lazy
from django_tables2 import SingleTableView

from .models import Office, OfficeType, Building
from .forms import OfficeTypeForm, BuildingForm, OfficeForm
from .tables import OfficeTable, OfficeTypeTable, BuildingTable


# Create your views here.
class OfficesView(SingleTableView):
    model = Office
    table_class = OfficeTable
    template_name = "shared/form_template.html"

    def get_context_data(self, **kwargs: Any) -> dict[str, Any]:
        context = super().get_context_data(**kwargs)

        context["heading"] = "Offices"

        return context
    
class OfficeUpdateView(UpdateView):
    model = Office
    form_class = OfficeForm
    template_name = 'forms/office_form.html'
    success_url = reverse_lazy('offices')

class OfficeDeleteView(DeleteView):
    model = Office
    template_name = "forms/office_confirm_delete.html"
    success_url = reverse_lazy("offices")

class OfficeTypesView(SingleTableView):
    model = OfficeType
    table_class = OfficeTypeTable
    template_name = "offices/offices.html"

    def get_context_data(self, **kwargs: Any) -> dict[str, Any]:
        context = super().get_context_data(**kwargs)

        context["heading"] = "Office Types"

        return context
    
class OfficeTypeUpdateView(UpdateView):
    model = OfficeType
    form_class = OfficeTypeForm
    template_name = 'forms/office_form.html'
    success_url = reverse_lazy('office_types')

class OfficeTypeDeleteView(DeleteView):
    model = OfficeType
    template_name = "forms/office_confirm_delete.html"
    success_url = reverse_lazy("office_types")
    
class BuildingsView(SingleTableView):
    model = Building
    table_class = BuildingTable
    template_name = "shared/form_template.html"

    def get_context_data(self, **kwargs: Any) -> dict[str, Any]:
        context = super().get_context_data(**kwargs)

        context["heading"] = "Buildings"

        return context
    
class BuildingUpdateView(UpdateView):
    model = Building
    form_class = BuildingForm
    template_name = "shared/form_template.html"
    success_url = reverse_lazy("buildings")

class BuildingDeleteView(DeleteView):
    model = Building
    template_name = "forms/office_confirm_delete.html"
    success_url = reverse_lazy("buildings")


def create_office_type_view(request):
    if request.method == 'POST':
        form = OfficeTypeForm(request.POST)
        
        if form.is_valid():
            form.save()

            return redirect('offices')
        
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
            form.save()

            return redirect('offices')
        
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
            form.save()

            return redirect('offices')
        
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

