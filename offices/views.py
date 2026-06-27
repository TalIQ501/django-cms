from django.shortcuts import render
from django.views.generic import UpdateView, DeleteView
from django.urls import reverse, reverse_lazy
from django.http import JsonResponse
from django_tables2 import SingleTableView
from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin
from django.contrib.auth.decorators import login_required, permission_required

from .models import Office, OfficeType, Building, OfficeAllocation
from .forms import OfficeTypeForm, BuildingForm, OfficeForm, OfficeAllocationForm
from .tables import OfficeTable, OfficeTypeTable, BuildingTable, OfficeAllocationTable


# Create your views here.
class OfficesView(LoginRequiredMixin, PermissionRequiredMixin, SingleTableView):
    model = Office
    table_class = OfficeTable
    template_name = "shared/table_template.html"
    permission_required = 'offices.view_office'
    raise_exception = True

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        context["heading"] = "Offices"

        if self.request.user.has_perm('offices.add_office'):
            context['btn_modal'] = reverse('offices:create')
            context['btn_modal_title'] = 'Create Office'

        return context
    
class OfficeUpdateView(LoginRequiredMixin, PermissionRequiredMixin, UpdateView):
    model = Office
    form_class = OfficeForm
    template_name = 'shared/partials/form_template.html'
    permission_required = 'offices.change_office'
    raise_exception = True

    def form_valid(self, form):
        form.save()
        return JsonResponse({ "success": True })

    def form_invalid(self, form):
        return render(self.request, self.template_name, { "form": form }, status=400)

class OfficeDeleteView(LoginRequiredMixin, PermissionRequiredMixin, DeleteView):
    model = Office
    template_name = "shared/partials/confirm_delete_template.html"
    permission_required = 'offices.delete_office'
    raise_exception = True
    success_url = reverse_lazy('offices:list')

    def delete(self, request, *args, **kwargs):
        self.get_object().delete()
        return JsonResponse({ "success": True })
    
class OfficeAllocationsView(LoginRequiredMixin, PermissionRequiredMixin, SingleTableView):
    model = OfficeAllocation
    table_class = OfficeAllocationTable
    template_name = "shared/table_template.html"
    permission_required = 'offices.view_officeallocation'
    raise_exception = True

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        context["heading"] = "Office Allocations"

        if self.request.user.has_perm('offices.add_officeallocation'):
            context['btn_modal'] = reverse('offices:allocations-create')
            context['btn_modal_title'] = 'Create Office Allocation'

        return context
    
class OfficeAllocationsUpdateView(LoginRequiredMixin, PermissionRequiredMixin, UpdateView):
    model = OfficeAllocation
    form_class = OfficeAllocationForm
    template_name = 'shared/partials/form_template.html'
    permission_required = 'offices.change_officeallocation'
    raise_exception = True

    def form_valid(self, form):
        form.save()
        return JsonResponse({ "success": True })

    def form_invalid(self, form):
        return render(self.request, self.template_name, { "form": form }, status=400)

class OfficeAllocationsDeleteView(LoginRequiredMixin, PermissionRequiredMixin, DeleteView):
    model = OfficeAllocation
    template_name = "shared/partials/confirm_delete_template.html"
    permission_required = 'offices.delete_officeallocation'
    raise_exception = True
    success_url = reverse_lazy('offices:allocations-list')

    def delete(self, request, *args, **kwargs):
        self.get_object().delete()
        return JsonResponse({ "success": True })

class OfficeTypesView(LoginRequiredMixin, PermissionRequiredMixin, SingleTableView):
    model = OfficeType
    table_class = OfficeTypeTable
    template_name = "shared/table_template.html"
    permission_required = 'offices.view_officetype'
    raise_exception = True

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        context["heading"] = "Office Types"

        if self.request.user.has_perm('offices.add_officetype'):
            context['btn_modal'] = reverse('offices:types-create')
            context['btn_modal_title'] = 'Create Office Type'

        return context
    
class OfficeTypeUpdateView(LoginRequiredMixin, PermissionRequiredMixin, UpdateView):
    model = OfficeType
    form_class = OfficeTypeForm
    template_name = 'shared/partials/form_template.html'
    permission_required = 'offices.change_officetype'
    raise_exception = True

    def form_valid(self, form):
        form.save()
        return JsonResponse({ "success": True })

    def form_invalid(self, form):
        return render(self.request, self.template_name, { "form": form }, status=400)

class OfficeTypeDeleteView(LoginRequiredMixin, PermissionRequiredMixin, DeleteView):
    model = OfficeType
    template_name = "shared/partials/confirm_delete_template.html"
    permission_required = 'offices.delete_officetype'
    raise_exception = True
    success_url = reverse_lazy('offices:types-list')
    
    def delete(self, request, *args, **kwargs):
        self.get_object().delete()
        return JsonResponse({ "success": True })
    
class BuildingsView(LoginRequiredMixin, PermissionRequiredMixin, SingleTableView):
    model = Building
    table_class = BuildingTable
    template_name = "shared/table_template.html"
    permission_required = 'offices.view_building'
    raise_exception = True

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        context["heading"] = "Buildings"

        if self.request.user.has_perm('offices.add_building'):
            context['btn_modal'] = reverse('offices:buildings-create')
            context['btn_modal_title'] = 'Create Building'

        return context
    
class BuildingUpdateView(LoginRequiredMixin, PermissionRequiredMixin, UpdateView):
    model = Building
    form_class = BuildingForm
    template_name = "shared/partials/form_template.html"
    permission_required = 'offices.change_building'
    raise_exception = True

    def form_valid(self, form):
        form.save()
        return JsonResponse({ "success": True })

    def form_invalid(self, form):
        return render(self.request, self.template_name, { "form": form }, status=400)

class BuildingDeleteView(DeleteView, LoginRequiredMixin):
    model = Building
    template_name = "shared/partials/confirm_delete_template.html"
    permission_required = 'offices.delete_building'
    raise_exception = True
    success_url = reverse_lazy('offices:buildings-list')

    def delete(self, request, *args, **kwargs):
        self.get_object().delete()
        return JsonResponse({ "success": True })

@login_required
@permission_required('offices.add_officetype', raise_exception=True)
def create_office_type_view(request):
    form = OfficeTypeForm(request.POST or None)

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
            'form_title': 'Create Office Type'
        }
    )

@login_required
@permission_required('offices.add_building', raise_exception=True)
def create_buildings_view(request):
    form = BuildingForm(request.POST or None)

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
            'form_title': 'Create Building',
        }
    )

@login_required
@permission_required('offices.add_office', raise_exception=True)
def create_office_view(request):
    form = OfficeForm(request.POST or None)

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
            'form_title': 'Create Offices',
        }
    )

@login_required
@permission_required('offices.add_office', raise_exception=True)
def create_office_allocation_view(request):
    form = OfficeAllocationForm(request.POST or None)

    def form_error(message=None):
        if message:
            form.add_error(None, message)
        return render(request, "shared/partials/form_template.html", {
            "form": form,
        })

    if request.method == 'POST':
        try:
            if not form.is_valid():
                print(form.errors.as_json())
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
            'form_title': 'Create Offices',
        }
    )