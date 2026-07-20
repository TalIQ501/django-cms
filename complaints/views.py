from django.shortcuts import render, get_object_or_404
from django.views.generic import UpdateView, DeleteView
from django.urls import reverse, reverse_lazy
from django.http import JsonResponse
from django_tables2 import SingleTableView, RequestConfig
from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin
from django.contrib.auth.decorators import login_required, permission_required
from django.db import transaction

from .models import Complaint, ComplaintCategory, ComplaintSubCategory, ComplaintType, ComplaintActionLog, Comment
from .forms import ComplaintCategoryForm, ComplaintSubCategoryForm, ComplaintTypeForm, ComplaintForm, ActionForm, CommentForm
from .tables import (
    ComplaintCategoryTable,
    ComplaintSubCategoryTable,
    ComplaintTypeTable,
    ComplaintTable,
    ComplaintHistoryTable,
    InboxTable,
    RemarksTable
)

# Create your views here.
class ComplaintCategoriesView(LoginRequiredMixin, PermissionRequiredMixin, SingleTableView):
    model = ComplaintCategory
    table_class = ComplaintCategoryTable
    template_name = "shared/table_template.html"
    permission_required = 'complaints.view_complaintcategory'
    raise_exception = True

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        context['heading'] = 'Complaint Categories'

        if self.request.user.has_perm('complaints.add_complaintcategory'):
            context['btn_modal'] = reverse('complaints:categories-create')
            context['btn_modal_title'] = 'Create Complaint Category'

        return context
        
class ComplaintCategoriesUpdateView(LoginRequiredMixin, PermissionRequiredMixin, UpdateView):
    model = ComplaintCategory
    form_class = ComplaintCategoryForm
    template_name = 'shared/partials/form_template.html'
    permission_required = 'complaints.change_complaintcategory'
    raise_exception = True
    
    def form_valid(self, form):
        form.save()
        return JsonResponse({ "success": True })

    def form_invalid(self, form):
        return render(self.request, self.template_name, { "form": form }, status=400)
    
class ComplaintCategoriesDeleteView(LoginRequiredMixin, PermissionRequiredMixin, DeleteView):
    model = ComplaintCategory
    template_name = "shared/partials/confirm_delete_template.html"
    permission_required = 'complaints.delete_complaintcategory'
    raise_exception = True
    success_url = reverse_lazy('complaints:categories-list')

    def delete(self, request, *args, **kwargs):
        self.get_object().delete()
        return JsonResponse({ "success": True })

class ComplaintSubCategoriesView(LoginRequiredMixin, PermissionRequiredMixin, SingleTableView):
    model = ComplaintSubCategory
    table_class = ComplaintSubCategoryTable
    template_name = "shared/table_template.html"
    permission_required = 'complaints.view_complaintsubcategory'
    raise_exception = True

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        context['heading'] = 'Complaint Sub Categories'

        if self.request.user.has_perm('complaints.add_complaintsubcategory'):
            context['btn_modal'] = reverse('complaints:subcategories-create')
            context['btn_modal_title'] = 'Create Complaint Subcategory'

        return context
    
class ComplaintSubCategoryUpdateView(LoginRequiredMixin, PermissionRequiredMixin, UpdateView):
    model = ComplaintSubCategory
    form_class = ComplaintSubCategoryForm
    template_name = 'shared/partials/form_template.html'
    permission_required = 'complaints.change_complaintsubcategory'
    raise_exception = True
    
    def form_valid(self, form):
        form.save()
        return JsonResponse({ "success": True })

    def form_invalid(self, form):
        return render(self.request, self.template_name, { "form": form }, status=400)

class ComplaintSubCategoryDeleteView(LoginRequiredMixin, PermissionRequiredMixin, DeleteView):
    model = ComplaintSubCategory
    template_name = "shared/partials/confirm_delete_template.html"
    permission_required = 'complaints.delete_complaintsubcategory'
    raise_exception = True
    success_url = reverse_lazy('complaints:subcategories-list')
    
    def delete(self, request, *args, **kwargs):
        self.get_object().delete()
        return JsonResponse({ "success": True })
        
class ComplaintTypesView(LoginRequiredMixin, PermissionRequiredMixin, SingleTableView):
    model = ComplaintType
    table_class = ComplaintTypeTable
    template_name = "shared/table_template.html"
    permission_required = 'complaints.view_complaint_type'
    raise_exception = True
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        context['heading'] = 'Complaint Types'

        if self.request.user.has_perm('complaints.add_complainttype'):
            context['btn_modal'] = reverse('complaints:types-create')
            context['btn_modal_title'] = 'Create Complaint Type'

        return context
    
class ComplaintTypeUpdateView(LoginRequiredMixin, PermissionRequiredMixin, UpdateView):
    model = ComplaintType
    form_class = ComplaintTypeForm
    template_name = 'shared/partials/form_template.html'
    permission_required = 'complaints.change_complainttype'
    raise_exception = True
    
    def form_valid(self, form):
        form.save()
        return JsonResponse({ "success": True })

    def form_invalid(self, form):
        return render(self.request, self.template_name, { "form": form }, status=400)

class ComplaintTypeDeleteView(LoginRequiredMixin, PermissionRequiredMixin, DeleteView):
    model = ComplaintType
    template_name = "shared/partials/confirm_delete_template.html"
    permission_required = 'complaints.delete_complainttype'
    raise_exception = True
    success_url = reverse_lazy('complaints:types-list')
    
    def delete(self, request, *args, **kwargs):
        self.get_object().delete()
        return JsonResponse({ "success": True })

class ComplaintView(LoginRequiredMixin, PermissionRequiredMixin, SingleTableView):
    model = Complaint
    table_class = ComplaintTable
    template_name = 'shared/table_template.html'
    permission_required = 'complaints.view_complaint'
    raise_exception = True

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        context['heading'] = 'Complaints'

        if self.request.user.has_perm('complaints.add_complaint'):
            context['btn_modal'] = reverse('complaints:submit')
            context['btn_modal_title'] = 'Submit Complaint'

        return context
    
    def get_queryset(self):
        user = self.request.user

        if user.is_superuser:
            return Complaint.objects.all()
        
        elif user.groups.filter(name='Coordinator').exists():
            return Complaint.objects.filter(complaint_type__complaint_subcategory__complaint_category__active_user=user)
        
        elif user.groups.filter(name='Initiator').exists():
            return Complaint.objects.filter(submitted_by=self.request.user)

        else:
            return Complaint.objects.none()
        
class InboxView(LoginRequiredMixin, PermissionRequiredMixin, SingleTableView):
    model = ComplaintActionLog
    table_class = InboxTable
    template_name = 'shared/table_template.html'
    permission_required = 'complaints.view_complaintactionlog'
    raise_exception = True

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        context['heading'] = 'Inbox'

        return context
    
    def get_queryset(self):
        return ComplaintActionLog.objects.select_related(
            "complaint",
            "marked_by",
            "marked_to"
        ).order_by(
            "complaint_id", 
            "-trs_time"
        ).distinct(
            "complaint_id"
        ).filter(
            marked_to=self.request.user
        )

@login_required
@permission_required('complaints.add_complaintcategory', raise_exception=True)
def create_complaint_categories_view(request):
    form = ComplaintCategoryForm(request.POST or None)

    def form_error(message=None):
        if message:
            form.add_error(None, message)
        return render(request, "partials/complaint_form.html", {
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
        "shared/partials/form_template.html",
        {
            'form': form,
            'form_title': 'Create Complaint Category'
        }
    )

@login_required
@permission_required('complaints.add_complaintsubcategory', raise_exception=True)
def create_complaint_subcategories_view(request):
    form = ComplaintSubCategoryForm(request.POST or None)

    def form_error(message=None):
        if message:
            form.add_error(None, message)
        return render(request, "partials/complaint_form.html", {
            "form": form,
        })

    if request.method == 'POST':
        try:
            if not form.is_valid():
                return form_error()

            result = form.save(commit=False)

            result.added_by = request.user

            result.save()

            messages.success(request, "Complaint Subcategory Created Successfully")
            return JsonResponse({ "success": True })
        except Exception:
            return form_error('Unexpected error occurred')
        
    return render(
        request,
        "shared/partials/form_template.html",
        {
            'form': form,
            'form_title': 'Create Complaint Sub Category'
        }
    )

@login_required
@permission_required('complaints.add_complainttype', raise_exception=True)
def create_complaint_types_view(request):
    form = ComplaintTypeForm(request.POST or None)

    def form_error(message=None):
        if message:
            form.add_error(None, message)
        return render(request, "partials/complaint_form.html", {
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
        "shared/partials/form_template.html",
        {
            'form': form,
            'form_title': 'Create Complaint Type'
        }
    )

@login_required
@permission_required('complaints.add_complaint', raise_exception=True)
def submit_complaint_view(request):
    categories = ComplaintCategory.objects.all()
    form = ComplaintForm(request.POST or None)

    def form_error(message=None):
        if message:
            form.add_error(None, message)
        return render(request, "partials/complaint_form.html", {
            "form": form,
            "categories": categories
        })

    if request.method == 'POST':
        try:
            if not form.is_valid():
                return form_error()

            category_id = request.POST.get('complaint_category')

            if not category_id:
                return form_error("Complaint category is required.")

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

            return JsonResponse({ "success": True })

        except ComplaintCategory.DoesNotExist:
            return form_error("Invalid complaint category selected.")

        except Exception:
            return form_error("Unexpected error occurred.")

    return render(request, "partials/complaint_form.html", {
        "form": form,
        "categories": categories
    })

@login_required
@permission_required('complaints.view_complaint', raise_exception=True)
def complaint_details_view(request, complaint_id):
    complaint = get_object_or_404(Complaint, id=complaint_id)

    last_log = (
        ComplaintActionLog.objects
        .filter(complaint=complaint)
        .order_by("-trs_time")
        .first()
    )

    history_qs = ComplaintActionLog.objects.filter(
        complaint=complaint
    ).order_by("-trs_time")

    comments_qs = Comment.objects.filter(
        complaint=complaint
    ).order_by("-trs_time")

    is_coordinator = request.user.groups.filter(name="Coordinator").exists()
    is_admin = request.user.groups.filter(name="Admin").exists()
    is_initator = request.user.groups.filter(name="Initiator").exists()

    is_marked = (
        ComplaintActionLog.objects
        .filter(complaint=complaint, marked_to=request.user)
        .order_by("-trs_time")
        .first()
    )

    is_actor = (
        last_log is not None
        and is_marked
        and (
            (last_log.mark_level == 1 and is_coordinator)
            or (last_log.mark_level == 2 and is_admin)
            or (last_log.mark_level == 0 and is_initator)
        )
    )

    action_form = ActionForm(request.POST or None)
    comment_form = CommentForm(request.POST or None)
    history_table = ComplaintHistoryTable(history_qs)
    remarks_table = RemarksTable(history_qs)

    context = {
        "id": complaint_id,
        "complaint": complaint,
        "action_form": action_form,
        "comment_form": comment_form,
        "is_actor": is_actor,
        "history_table": history_table,
        "remarks_table": remarks_table,
        "comments": comments_qs
    }

    def form_error(error_form, message=None, ):
        if message:
            error_form.add_error(None, message)
        return render(request, "partials/complaint_details.html", context)
    
    if request.method == 'POST':
        if "submit_action" in request.POST and is_actor:
            try:
                if not action_form.is_valid():
                    return form_error(action_form)
            
                result = action_form.save(commit=False)

                result.marked_by = request.user
                result.order_by = request.user
                result.complaint = last_log.complaint

                if last_log.mark_level == 1:
                    result.marked_to = complaint.submitted_by
                    
                    if result.action == "resolved":
                        result.mark_level = 0
                    else:
                        result.mark_level = 1

                result.save()

            except Exception:
                return form_error(action_form, "Unexpected error occurred")
            
        elif "submit_comment" in request.POST:
            try:
                if not comment_form.is_valid():
                    return form_error(comment_form)
            
                result = comment_form.save(commit=False)

                result.made_by = request.user
                result.complaint = last_log.complaint

                result.save()

            except Exception:
                return form_error(comment_form, "Unexpected error occurred.")

    return render(request, "partials/complaint_details.html", context)


@login_required
@permission_required('complaints.view_complaintactionlog', raise_exception=True)
def complaint_action_logs_view(request, complaint_id):
    complaint = get_object_or_404(Complaint, id=complaint_id)

    qs = ComplaintActionLog.objects.filter(
        complaint=complaint
    ).order_by("trs_time")

    table = ComplaintHistoryTable(qs)
    
    RequestConfig(request).configure(table)

    return render(request, "shared/table_template.html", {
        "table": table,
        "heading": f"Action Log - Complaint #{complaint_id}"
    })