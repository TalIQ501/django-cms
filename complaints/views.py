from django.shortcuts import render, redirect, get_object_or_404
from django.views.generic import UpdateView, DeleteView
from django.urls import reverse, reverse_lazy
from django_tables2 import SingleTableView, RequestConfig
from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.decorators import login_required
from django.db import transaction

from .models import Complaint, ComplaintCategory, ComplaintSubCategory, ComplaintType, ComplaintActionLog
from .forms import ComplaintCategoryForm, ComplaintSubCategoryForm, ComplaintTypeForm, ComplaintForm
from .tables import ComplaintCategoryTable, ComplaintSubCategoryTable, ComplaintTypeTable, ComplaintTable, ComplaintHistoryTable

# Create your views here.
class ComplaintCategoriesView(LoginRequiredMixin, SingleTableView):
    model = ComplaintCategory
    table_class = ComplaintCategoryTable
    template_name = "shared/table_template.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        context['heading'] = 'Complaint Categories'
        context["create_url"] = reverse('complaints:categories-create')

        return context
        
class ComplaintCategoriesUpdateView(LoginRequiredMixin, UpdateView):
    model = ComplaintCategory
    form_class = ComplaintCategoryForm
    template_name = 'shared/form_template.html'
    success_url = reverse_lazy('complaints:categories-list')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        context["form_title"] = "Edit Complaint Category"

        return context
    
class ComplaintCategoriesDeleteView(LoginRequiredMixin, DeleteView):
    model = ComplaintCategory
    template_name = "shared/confirm_delete_template.html"
    success_url = reverse_lazy("complaints:categories-list")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        context["cancel_url"] = reverse_lazy('complaints:categories-list')

        return context

class ComplaintSubCategoriesView(LoginRequiredMixin, SingleTableView):
    model = ComplaintSubCategory
    table_class = ComplaintSubCategoryTable
    template_name = "shared/table_template.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        context['heading'] = 'Complaint Sub Categories'
        context["create_url"] = reverse('complaints:subcategories-create')

        return context
    
class ComplaintSubCategoryUpdateView(LoginRequiredMixin ,UpdateView):
    model = ComplaintSubCategory
    form_class = ComplaintSubCategoryForm
    template_name = 'shared/form_template.html'
    success_url = reverse_lazy('complaints:subcategories-list')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        context["form_title"] = "Edit Complaint Sub-Category"

        return context

class ComplaintSubCategoryDeleteView(LoginRequiredMixin ,DeleteView):
    model = ComplaintSubCategory
    template_name = "shared/confirm_delete_template.html"
    success_url = reverse_lazy("complaints:subcategories-list")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        context["cancel_url"] = reverse_lazy('complaints:subcategories-list')

        return context
        
class ComplaintTypesView(LoginRequiredMixin, SingleTableView):
    model = ComplaintType
    table_class = ComplaintTypeTable
    template_name = "shared/table_template.html"
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        context['heading'] = 'Complaint Types'
        context["create_url"] = reverse('complaints:types-create')

        return context
    
class ComplaintTypeUpdateView(LoginRequiredMixin, UpdateView):
    model = ComplaintType
    form_class = ComplaintTypeForm
    template_name = 'shared/form_template.html'
    success_url = reverse_lazy('complaints:types-list')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        context["form_title"] = "Edit Complaint Type"

        return context

class ComplaintTypeDeleteView(LoginRequiredMixin, DeleteView):
    model = ComplaintType
    template_name = "shared/confirm_delete_template.html"
    success_url = reverse_lazy("complaints:types-list")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        context["cancel_url"] = reverse_lazy('complaints:types-list')

        return context

class ComplaintView(LoginRequiredMixin, SingleTableView):
    model = Complaint
    table_class = ComplaintTable
    template_name = 'shared/table_template.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        context['heading'] = 'Complaints'
        context["create_url"] = reverse('complaints:submit')

        return context
    
    def get_queryset(self):
        user = self.request.user

        if user.is_superuser:
            return Complaint.objects.all()
        
        elif user.groups.filter(name='Coordinator').exists():
            return Complaint.objects.filter(complaint_type__complaint_subcategory__complaint_category__active_user=user)
        
        elif user.groups.filter(name='Basic').exists():
            return Complaint.objects.filter(submitted_by=self.request.user)

        else:
            return Complaint.objects.none()

@login_required
def create_complaint_categories_view(request):
    if request.method == 'POST':
        form = ComplaintCategoryForm(request.POST)

        if form.is_valid():
            result = form.save(commit=False)

            result.added_by = request.user

            result.save()

            return redirect('complaints:categories-list')
        
    else:
        form = ComplaintCategoryForm()

    return render(
        request,
        "shared/form_template.html",
        {
            'form': form,
            'form_title': 'Create Complaint Category'
        }
    )

@login_required
def create_complaint_subcategories_view(request):
    if request.method == 'POST':
        form = ComplaintSubCategoryForm(request.POST)

        if form.is_valid():
            result = form.save(commit=False)

            result.added_by = request.user

            result.save()

            return redirect('complaints:subcategories-list')
        
    else:
        form = ComplaintSubCategoryForm()

    return render(
        request,
        "shared/form_template.html",
        {
            'form': form,
            'form_title': 'Create Complaint Sub Category'
        }
    )

@login_required
def create_complaint_types_view(request):
    if request.method == 'POST':
        form = ComplaintTypeForm(request.POST)

        if form.is_valid():
            result = form.save(commit=False)

            result.added_by = request.user

            result.save()

            return redirect('complaints:types-list')
        
    else:
        form = ComplaintTypeForm()

    return render(
        request,
        "shared/form_template.html",
        {
            'form': form,
            'form_title': 'Create Complaint Type'
        }
    )

@login_required
def submit_complaint_view(request):
    categories = ComplaintCategory.objects.all()

    if request.method == 'POST':
        form = ComplaintForm(request.POST)

        try:
            if not form.is_valid():
                messages.error(request, "Please fix the errors in the form.")
                return render(request, "forms/complaint_form.html", {
                    "form": form,
                    "categories": categories
                })

            category_id = request.POST.get('complaint_category')

            if not category_id:
                messages.error(request, "Complaint category is required.")
                return render(request, "forms/complaint_form.html", {
                    "form": form,
                    "categories": categories
                })

            category = ComplaintCategory.objects.get(id=category_id)
            active_user = category.active_user

            with transaction.atomic():
                complaint = form.save(commit=False)
                complaint.submitted_by = request.user
                complaint.status = 'ACTIVE'
                complaint.save()

                ComplaintActionLog.objects.create(
                    complaint=complaint,
                    marked_by=request.user,
                    marked_to=active_user,
                    mark_level=1,
                    order_by=request.user,
                    action='initiated'
                )

            messages.success(request, "Complaint submitted successfully.")
            return redirect('complaints:list')

        except ComplaintCategory.DoesNotExist:
            messages.error(request, "Invalid complaint category selected.")

        except Exception:
            messages.error(request, "Unexpected error occurred while submitting complaint.")

    else:
        form = ComplaintForm()

    return render(request, "forms/complaint_form.html", {
        "form": form,
        "categories": categories
    })

@login_required
def complaint_action_logs_view(request, complaint_id):
    complaint = get_object_or_404(Complaint, id=complaint_id)

    qs = ComplaintActionLog.objects.filter(
        complaint=complaint
    ).order_by("trs_time")

    table = ComplaintHistoryTable(qs)
    
    RequestConfig(request).configure(table)

    return render(request, "shared/table_template.html", {
        "table": table,
        "heading": f"Action Log"
    })