from django.urls import path

from .views import (
    submit_complaint_view,
    create_complaint_categories_view,
    create_complaint_subcategories_view,
    create_complaint_types_view,
    complaint_details_view,
    complaint_action_logs_view,
    ComplaintView,
    ComplaintCategoriesView,
    ComplaintCategoriesUpdateView,
    ComplaintCategoriesDeleteView,
    ComplaintSubCategoriesView,
    ComplaintSubCategoryUpdateView,
    ComplaintSubCategoryDeleteView,
    ComplaintTypesView,
    ComplaintTypeUpdateView,
    ComplaintTypeDeleteView,
    InboxView
)

from .api_views import (
    ComplaintCategoryList,
    ComplaintCategoryCreate,
    ComplaintCategoryUpdate,
    ComplaintCategoryDelete,
    ComplaintSubCategoryList,
    ComplaintSubCategoryCreate,
    ComplaintSubCategoryUpdate,
    ComplaintSubCategoryDelete,
    ComplaintTypeList,
    ComplaintTypeCreate,
    ComplaintTypeUpdate,
    ComplaintTypeDelete,
    ComplaintList,
    ComplaintCreate,
    ComplaintDetail,
    ComplaintActionCreate,
    ComplaintMarkGet,
    ComplaintHistoryList,
    CommentList,
    CommentCreate,
    InboxList,
    GenericReport,
    DetailedReport,
    FullReport,
    CompanyWiseReport,
    ComplaintMarkCreate,
    RunEscalationView
)

app_name = 'complaints'

urlpatterns = [
    # Complaints Main
    path('', ComplaintView.as_view(), name='list'),
    path('details/<int:complaint_id>', complaint_details_view, name='details'),
    path('submit', submit_complaint_view, name='submit'),
    path('logs/<int:complaint_id>', complaint_action_logs_view, name='logs'),

    # Inbox
    path('inbox', InboxView.as_view(), name='inbox'),

    # Complaint Categories
    path('categories', ComplaintCategoriesView.as_view(), name='categories-list'),
    path('categories/create', create_complaint_categories_view, name='categories-create'),
    path('categories/<int:pk>/edit', ComplaintCategoriesUpdateView.as_view(), name='categories-edit'),
    path('categories/<int:pk>/delete', ComplaintCategoriesDeleteView.as_view(), name='categories-delete'),

    # Complaint Sub-Categories
    path('subcategories', ComplaintSubCategoriesView.as_view(), name='subcategories-list'),
    path('subcategories/create', create_complaint_subcategories_view, name='subcategories-create'),
    path('subcategories/<int:pk>/edit', ComplaintSubCategoryUpdateView.as_view(), name='subcategories-edit'),
    path('subcategories/<int:pk>/delete', ComplaintSubCategoryDeleteView.as_view(), name='subcategories-delete'),

    # Complaint Types
    path('types', ComplaintTypesView.as_view(), name='types-list'),
    path('types/create', create_complaint_types_view, name='types-create'),
    path('types/<int:pk>/edit', ComplaintTypeUpdateView.as_view(), name='types-edit'),
    path('types/<int:pk>/delete', ComplaintTypeDeleteView.as_view(), name='types-delete'),

    # Read APIs
    path('api/categories/', ComplaintCategoryList.as_view()),
    path('api/categories/create/', ComplaintCategoryCreate.as_view()),
    path('api/categories/<int:pk>/edit/', ComplaintCategoryUpdate.as_view()),
    path('api/categories/<int:pk>/delete/', ComplaintCategoryDelete.as_view()),

    path('api/subcategories/', ComplaintSubCategoryList.as_view()),
    path('api/subcategories/create/', ComplaintSubCategoryCreate.as_view()),
    path('api/subcategories/<int:pk>/edit/', ComplaintSubCategoryUpdate.as_view()),
    path('api/subcategories/<int:pk>/delete/', ComplaintSubCategoryDelete.as_view()),

    path('api/types/', ComplaintTypeList.as_view()),
    path('api/types/create/', ComplaintTypeCreate.as_view()),
    path('api/types/<int:pk>/edit/', ComplaintTypeUpdate.as_view()),
    path('api/types/<int:pk>/delete/', ComplaintTypeDelete.as_view()),

    path('api/complaints/', ComplaintList.as_view()),
    path('api/complaints/create/', ComplaintCreate.as_view()),
    path('api/complaints/<int:complaint_id>/', ComplaintDetail.as_view()),
    path('api/complaints/<int:complaint_id>/history/', ComplaintHistoryList.as_view()),
    path('api/complaints/<int:complaint_id>/comments/', CommentList.as_view()),
    path('api/complaints/<int:complaint_id>/action/', ComplaintActionCreate.as_view()),
    path('api/complaints/<int:complaint_id>/mark-data/', ComplaintMarkGet.as_view()),
    path('api/complaints/<int:complaint_id>/mark-complaint/', ComplaintMarkCreate.as_view()),
    path('api/complaints/<int:complaint_id>/comments/create/', CommentCreate.as_view()),

    path('api/inbox/', InboxList.as_view()),
    path('api/report/', GenericReport.as_view()),
    path('api/report-detail/', DetailedReport.as_view()),
    path('api/report-full/', FullReport.as_view()),
    path('api/report-company-wise/', CompanyWiseReport.as_view()),

    path('api/tasks/escalate-complaints/', RunEscalationView.as_view())
]
